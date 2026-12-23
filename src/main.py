import os

from dotenv import load_dotenv
from src.clients.groupme_client import GroupMeClient

load_dotenv()


def main():
    access_token = os.getenv("GROUPME_ACCESS_TOKEN")

    client = GroupMeClient(access_token)

    groups = client.get_groups()

    for group in groups:
        print(f"ID: {group['id']} | Name: {group['name']}")


if __name__ == "__main__":
    main()