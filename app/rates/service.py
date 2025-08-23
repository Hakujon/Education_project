from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, UTC, timedelta

from app.rates.models import Rate
from app.rates.schemas import CurrencyBase
from app.rates.dao import RateDao
from app.rates.utils import RateGetter


class RateService():

    @classmethod
    async def find_one_rate(
        cls, currency_1: CurrencyBase, currency_2: CurrencyBase,
        db_session: AsyncSession
    ) -> Rate:
        rate_db = await RateDao.get_rate_or_none(currency_1=currency_1,
                                                 currency_2=currency_2,
                                                 db_session=db_session)
        if rate_db is None or (
            rate_db.updated_at > datetime.now(UTC) - timedelta(days=1)
                ):
            currency = currency_2.name
            rate = await RateGetter.get_one_rate(currency_2=currency)
            if rate_db:
                updated_rate_db = await RateDao.update_rate(
                    db_rate=rate_db,
                    rate=rate[currency],
                    db_session=db_session
                )
                rate_db = updated_rate_db
            else:
                rate_db = await RateDao.create_rate(currency_1=currency_1,
                                                    currency_2=currency_2,
                                                    rate=rate[currency],
                                                    db_session=db_session)
        assert rate_db is not None
        return rate_db

    @classmethod
    async def find_all_rates(
        cls,
        currency_1: CurrencyBase,
        db_session: AsyncSession
    ) -> list[Rate]:
        currencies_in_service = await RateGetter.get_currencies()
        rates_db_format: list[Rate] = []
        for currency in currencies_in_service:
            rate_db_format = await cls.find_one_rate(
                currency_1=currency_1,
                currency_2=currency,
                db_session=db_session
            )
            rates_db_format.append(rate_db_format)
        return rates_db_format

    @classmethod
    async def write_rate_manually(
        cls,
        currency_1: CurrencyBase,
        currency_2: CurrencyBase,
        rate: float,
        db_session: AsyncSession
    ) -> Rate:
        rate_from_db = await RateService.find_one_rate(
            currency_1=currency_1,
            currency_2=currency_2,
            db_session=db_session
        )
        if rate_from_db:
            updated_rate = await RateDao.update_rate(
                db_rate=rate_from_db,
                rate=rate,
                db_session=db_session
                )
            return updated_rate
        else:
            new_rate = await RateDao.create_rate(
                currency_1=currency_1,
                currency_2=currency_2,
                rate=rate,
                db_session=db_session
                )
            return new_rate

    @classmethod
    async def delete_rate(
        cls,
        currency_1: CurrencyBase,
        currency_2: CurrencyBase,
        db_session: AsyncSession
    ) -> dict[str, str]:
        rate_for_delete = await cls.find_one_rate(
            currency_1=currency_1,
            currency_2=currency_2,
            db_session=db_session
        )
        if not rate_for_delete:
            raise ValueError("Rate Not Found")
        message = await RateDao.delete_rate(
            rate=rate_for_delete,
            db_session=db_session
        )
        return message
