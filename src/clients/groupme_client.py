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
        limit: int = 20
    ) -> list[dict]:

        response = requests.get(
            f"{self.BASE_URL}/groups/{group_id}/messages",
            headers=self.headers,
            params={"limit": limit},
            timeout=15
        )

        if response.status_code == 304:
            return []

        response.raise_for_status()

        return response.json()["response"]["messages"]