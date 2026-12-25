import re
from datetime import datetime
from zoneinfo import ZoneInfo


class ChoreService:

    MATCH_WINDOW_SECONDS = 600

    @staticmethod
    def has_chore_tag(message: dict) -> bool:
        text = message.get("text") or ""

        return bool(
            re.search(r"(?<!\w)#chore\b", text, re.IGNORECASE)
        )

    @staticmethod
    def has_image(message: dict) -> bool:
        return any(
            attachment.get("type") == "image"
            for attachment in message.get("attachments", [])
        )

    @staticmethod
    def is_system_message(message: dict) -> bool:
        return (
            bool(message.get("system"))
            or message.get("user_id") == "system"
        )

    @staticmethod
    def get_reply_attachment(message: dict) -> dict | None:
        for attachment in message.get("attachments", []):
            if attachment.get("type") == "reply":
                return attachment

        return None

    @classmethod
    def is_chore_submission(cls, message: dict) -> bool:

        if cls.is_system_message(message):
            return False

        return (
            cls.has_chore_tag(message)
            and cls.has_image(message)
        )

    @classmethod
    def find_chore_submissions(
        cls,
        messages: list[dict],
        resident_ids: set[str]
    ) -> list[dict]:

        pictures_by_id = {}
        latest_picture_by_user = {}
        valid_chores = {}
        processed_messages = set()

        # GroupMe returns newest messages first.
        # Process oldest messages first instead.
        for message in reversed(messages):

            user_id = message.get("user_id")
            message_id = message["id"]

            if cls.is_system_message(message):
                continue

            if user_id not in resident_ids:
                continue

            if message_id in processed_messages:
                continue

            processed_messages.add(message_id)

            # Record picture submissions
            if cls.has_image(message):

                pictures_by_id[message_id] = message
                latest_picture_by_user[user_id] = message

                # Case 1: Picture with #chore caption
                if cls.is_chore_submission(message):
                    valid_chores[message_id] = message

                continue

            if not cls.has_chore_tag(message):
                continue

            reply = cls.get_reply_attachment(message)

            # Case 2: Direct reply to a picture
            if reply is not None:

                reply_id = (
                    reply.get("reply_id")
                    or reply.get("base_reply_id")
                )

                picture = pictures_by_id.get(reply_id)

                if picture and picture["user_id"] == user_id:
                    valid_chores[picture["id"]] = picture

                continue

            # Case 3: Separate #chore within 10 minutes
            picture = latest_picture_by_user.get(user_id)

            if picture is None:
                continue

            time_difference = (
                message["created_at"]
                - picture["created_at"]
            )

            if 0 <= time_difference <= cls.MATCH_WINDOW_SECONDS:
                valid_chores[picture["id"]] = picture

        return list(valid_chores.values())

    @staticmethod
    def limit_to_one_chore_per_day(
        chores: list[dict]
    ) -> list[dict]:

        timezone = ZoneInfo("America/Chicago")

        daily_chores = {}

        for chore in chores:

            user_id = chore["user_id"]

            chore_date = datetime.fromtimestamp(
                chore["created_at"],
                tz=timezone
            ).date()

            key = (user_id, chore_date)

            if key not in daily_chores:
                daily_chores[key] = chore

            elif chore["created_at"] < daily_chores[key]["created_at"]:
                daily_chores[key] = chore

        return list(daily_chores.values())

    @staticmethod
    def aggregate_weekly_chores(
        residents: list[dict],
        credited_chores: list[dict],
        weekly_requirement: int = 5
    ) -> list[dict]:

        weekly_counts = {}

        # Initialize every resident with zero chores
        for resident in residents:
            user_id = resident["user_id"]

            weekly_counts[user_id] = {
                "user_id": user_id,
                "name": resident["nickname"],
                "chore_count": 0
            }

        # Count credited chores
        for chore in credited_chores:
            user_id = chore["user_id"]

            if user_id in weekly_counts:
                weekly_counts[user_id]["chore_count"] += 1

        # Evaluate weekly progress
        for resident in weekly_counts.values():

            chore_count = resident["chore_count"]

            resident["remaining_chores"] = max(
                0, weekly_requirement - chore_count
            )

            resident["requirement_met"] = (
                chore_count >= weekly_requirement
            )

        return list(weekly_counts.values())