import os

from dotenv import load_dotenv
from src.clients.groupme_client import GroupMeClient
from src.services.chore_service import ChoreService

load_dotenv()


def main():
    access_token = os.getenv("GROUPME_ACCESS_TOKEN")
    group_id = os.getenv("GROUPME_GROUP_ID")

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

    print("\nResidents:")

    for resident in residents:
        print(resident["user_id"], resident["nickname"])

    print(f"\nTotal residents: {len(residents)}")

    resident_ids = {
        resident["user_id"]
        for resident in residents
    }

    messages = client.get_messages(group_id, limit=100)

    valid_chores = [
        message for message in messages
        if message.get("user_id") in resident_ids
        and ChoreService.is_chore_submission(message)
    ]

    print(f"\nTotal messages retrieved: {len(messages)}")
    print(f"Valid chore submissions: {len(valid_chores)}")

    for chore in valid_chores:
        print(
            f"Resident: {chore['name']} | "
            f"Message ID: {chore['id']}"
        )


if __name__ == "__main__":
    main()