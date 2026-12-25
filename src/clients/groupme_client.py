import requests


class GroupMeClient:

    BASE_URL = "https://api.groupme.com/v3"

    def __init__(self, access_token: str):
        if not access_token:
            raise ValueError("GroupMe access token is required")

        self.headers = {
            "X-Access-Token": access_token
        }

    def get_groups(self) -> list[dict]:
        response = requests.get(
            f"{self.BASE_URL}/groups",
            headers=self.headers,
            params={
                "per_page": 100,
                "omit": "memberships"
            },
            timeout=15
        )

        response.raise_for_status()

        return response.json()["response"]

    def get_members(self, group_id: str) -> list[dict]:
        response = requests.get(
            f"{self.BASE_URL}/groups/{group_id}",
            headers=self.headers,
            timeout=15
        )

        response.raise_for_status()

        return response.json()["response"]["members"]

    def get_messages(
        self,
        group_id: str,
        limit: int = 100,
        before_id: str | None = None
    ) -> list[dict]:

        params = {"limit": limit}

        if before_id is not None:
            params["before_id"] = before_id

        response = requests.get(
            f"{self.BASE_URL}/groups/{group_id}/messages",
            headers=self.headers,
            params=params,
            timeout=15
        )

        if response.status_code == 304:
            return []

        response.raise_for_status()

        return response.json()["response"]["messages"]

    def get_messages_in_range(
        self,
        group_id: str,
        start_timestamp: int,
        end_timestamp: int
    ) -> list[dict]:

        all_messages = []
        before_id = None
        seen_cursors = set()

        while True:

            messages = self.get_messages(
                group_id=group_id,
                limit=100,
                before_id=before_id
            )

            if not messages:
                return all_messages

            for message in messages:

                created_at = message["created_at"]

                if created_at < start_timestamp:
                    return all_messages

                if created_at <= end_timestamp:
                    all_messages.append(message)

            before_id = messages[-1]["id"]

            if before_id in seen_cursors:
                raise RuntimeError("Pagination cursor repeated")

            seen_cursors.add(before_id)