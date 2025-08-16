import requests

from app.config import settings


class RateGetter():
    def __init__(self) -> None:
        self.key = settings.API_KEY

    def get_rates(self) -> dict[str, str]:
        url = (f"https://openexchangerates.org/api/latest.json?"
               f"app_id={self.key}"
               )
        headers = {"accept": "application/json"}

        response = requests.get(url=url, headers=headers)
        return response.json()


getter = RateGetter()
print(getter.get_rates())
