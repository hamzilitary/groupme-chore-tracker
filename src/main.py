import os

from dotenv import load_dotenv
from src.clients.groupme_client import GroupMeClient
from src.services.chore_service import ChoreService
from datetime import datetime
from zoneinfo import ZoneInfo
from src.utils.date_utils import get_current_week_start

load_dotenv()


def main():
    access_token = os.getenv("GROUPME_ACCESS_TOKEN")
    group_id = os.getenv("GROUPME_GROUP_ID")

    if not group_id:
        raise ValueError("GroupMe group ID is required")

    staff_ids = {
        user_id.strip()
        for user_id in os.getenv("STAFF_USER_IDS", "").split(",")
        if user_id.strip()
    }

    client = GroupMeClient(access_token)

    members = client.get_members(group_id)

    residents = [
        member for member in members
        if member["user_id"] not in staff_ids
    ]

    resident_ids = {
        resident["user_id"]
        for resident in residents
    }

    print("\nResidents:")

    for resident in residents:
        print(resident["user_id"], resident["nickname"])

    print(f"\nTotal residents: {len(residents)}")

    now = datetime.now(ZoneInfo("America/Chicago"))

    week_start = get_current_week_start(now)

    start_timestamp = int(week_start.timestamp())
    end_timestamp = int(now.timestamp())

    print(f"\nWeek start: {week_start}")
    print(f"Current time: {now}")

    messages = client.get_messages_in_range(
        group_id=group_id,
        start_timestamp=start_timestamp,
        end_timestamp=end_timestamp
    )

    if messages:
        timezone = ZoneInfo("America/Chicago")

        newest_message = datetime.fromtimestamp(
            messages[0]["created_at"],
            tz=timezone
        )

        oldest_message = datetime.fromtimestamp(
            messages[-1]["created_at"],
            tz=timezone
        )

        print(f"\nNewest message: {newest_message}")
        print(f"Oldest message: {oldest_message}")

    valid_chores = ChoreService.find_chore_submissions(
        messages,
        resident_ids
    )

    credited_chores = ChoreService.limit_to_one_chore_per_day(
        valid_chores
    )

    weekly_requirement = int(
        os.getenv("WEEKLY_CHORE_REQUIREMENT", "5")
    )

    weekly_results = ChoreService.aggregate_weekly_chores(
        residents,
        credited_chores,
        weekly_requirement
    )

    print(f"\nTotal messages retrieved: {len(messages)}")
    print(f"Valid chore submissions: {len(valid_chores)}")
    print(f"Credited chores: {len(credited_chores)}")
    print(f"Duplicate daily submissions: {len(valid_chores) - len(credited_chores)}")

    for chore in credited_chores:

        chore_date = datetime.fromtimestamp(
            chore["created_at"],
            tz=ZoneInfo("America/Chicago")
        ).date()

        print(
            f"Resident: {chore['name']} | "
            f"Date: {chore_date} | "
            f"Message ID: {chore['id']}"
        )

    print("\nWeekly Resident Report:")
    print("-" * 50)

    for resident in weekly_results:

        status = (
            "COMPLETE"
            if resident["requirement_met"]
            else "IN PROGRESS"
        )

        print(
            f"{resident['name']} | "
            f"Chores: {resident['chore_count']}/{weekly_requirement} | "
            f"Remaining: {resident['remaining_chores']} | "
            f"Status: {status}"
        )

   


if __name__ == "__main__":
    main()