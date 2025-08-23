import httpx

from app.config import settings
from app.rates.exceptions import ExternalServiceException


class RateGetter():
    key = settings.API_KEY

    @classmethod
    async def get_rates(cls, base: str = "USD") -> dict[str, float]:
        url = (f"https://openexchangerates.org/api/latest.json?base={base}&"
               f"app_id={cls.key}"
               )
        headers = {"accept": "application/json"}
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url=url, headers=headers)
                response_json = response.json()
                if "rates" not in response_json:
                    raise ValueError(f"Unexpected response: {response_json}")

                rates = response_json["rates"]
            except httpx.RequestError as e:
                raise ExternalServiceException(
                    f"Invalid request: {e}"
                    ) from e
            except ValueError as e:
                raise ExternalServiceException(
                    f"invalid data: {e}"
                    ) from e
            except Exception as e:
                raise ExternalServiceException(
                    f"Unexpected exception: {e}"
                    ) from e

        return rates

    @classmethod
    async def get_one_rate(cls, currency_2: str,  base: str = "USD"):
        rates = await cls.get_rates()
        rate = {
            currency: value for currency, value in rates.items()
            if currency == currency_2
            }
        return rate

    @classmethod
    async def get_currencies(cls):
        url = (f"https://openexchangerates.org/api/currencies.json"
               f"&app_id={cls.key}"
               )
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url=url)
                currencies = response.json()
                # response_json = response.json()
            except httpx.RequestError as e:
                raise ExternalServiceException(
                    f"Invalid request: {e}"
                    ) from e
            except ValueError as e:
                raise ExternalServiceException(
                    f"Invalid data: {e}"
                    ) from e
            except Exception as e:
                raise ExternalServiceException(
                    f"Unexpected exception: {e}"
                    ) from e
        return list(currencies)
