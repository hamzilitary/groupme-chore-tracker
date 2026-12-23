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