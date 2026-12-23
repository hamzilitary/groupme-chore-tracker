import re


class ChoreService:

    @staticmethod
    def is_chore_submission(message: dict) -> bool:

        if message.get("system") or message.get("user_id") == "system":
            return False

        text = message.get("text") or ""

        has_chore_tag = bool(
            re.search(r"(?<!\w)#chore\b", text, re.IGNORECASE)
        )

        has_image = any(
            attachment.get("type") == "image"
            for attachment in message.get("attachments", [])
        )

        return has_chore_tag and has_image