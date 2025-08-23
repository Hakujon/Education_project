from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError

from app.rates.exceptions import DatabaseException
from app.rates.models import Currency, Rate
from app.rates.schemas import CurrencyBase


class CurrencyDAO:
    model = Currency

    @classmethod
    async def create_currency(
        cls, currency: CurrencyBase, db_session: AsyncSession
    ) -> Currency:
        new_currency = cls.model(**currency.model_dump())
        db_session.add(new_currency)
        try:
            await db_session.commit()
        except SQLAlchemyError as e:
            await db_session.rollback()
            raise DatabaseException(f"database exception: {e}") from e

        await db_session.refresh(new_currency)
        return new_currency

    @classmethod
    async def get_currency_or_none(
        cls, currency: CurrencyBase, db_session: AsyncSession
    ) -> Currency | None:
        query = select(cls.model).filter_by(currency_name=currency.name)
        try:
            result = await db_session.execute(query)
            db_currency: Currency | None = result.scalars().one_or_none()
        except SQLAlchemyError as e:
            raise DatabaseException(f"database exc: {e}") from e
        return db_currency

    @classmethod
    async def delete_currency(
        cls, currency: CurrencyBase, db_session: AsyncSession
    ) -> dict[str, str]:
        query = delete(cls.model).filter_by(currency_name=currency.name)
        await db_session.execute(query)
        try:
            await db_session.commit()
        except SQLAlchemyError as e:
            await db_session.rollback()
            raise DatabaseException(f"database exc: {e}") from e
        return {"message":
                f"Currency: {currency.name} was deleted"}


class RateDao:
    model = Rate

    @classmethod
    async def create_rate(
        cls,
        currency_1: CurrencyBase,
        currency_2: CurrencyBase,
        rate: float,
        db_session: AsyncSession
    ) -> Rate:
        db_currency_1 = await CurrencyDAO.get_currency_or_none(
            currency=currency_1, db_session=db_session)
        if not db_currency_1:
            db_currency_1 = await CurrencyDAO.create_currency(
                currency=currency_1, db_session=db_session)
        db_currency_2 = await CurrencyDAO.get_currency_or_none(
            currency=currency_2, db_session=db_session
        )
        if not db_currency_2:
            db_currency_2 = await CurrencyDAO.create_currency(
                currency=currency_2, db_session=db_session
            )
        new_rate = cls.model(currency_1_id=db_currency_1.id,
                             currency_2_id=db_currency_2.id,
                             rate=rate)
        db_session.add(new_rate)
        try:
            await db_session.commit()
        except SQLAlchemyError as e:
            await db_session.rollback()
            raise DatabaseException(f"database exc: {e}") from e
        await db_session.refresh(new_rate)
        return new_rate

    # @classmethod
    # async def get_all_rates(
    #     cls,
    #     currency_1: CurrencyBase,
    #     db_session: AsyncSession
    # ) -> list[Rate] | None:
    #     db_currency_1 = await CurrencyDAO.get_currency(
    #         currency=currency_1, db_session=db_session
    #     )
    #     if not db_currency_1:
    #         raise Exception
    #     query = select(cls.model).filter_by(currency_1_id=db_currency_1.id)
    #     result = await db_session.execute(query)
    #     if not result:
    #         return None
    #     rates = list(result.scalars().all())
    #     return rates

    @classmethod
    async def get_rate_or_none(
        cls,
        currency_1: CurrencyBase,
        currency_2: CurrencyBase,
        db_session: AsyncSession
    ) -> Rate | None:
        try:
            db_currency_1 = await CurrencyDAO.get_currency_or_none(
                currency=currency_1, db_session=db_session
            )

            db_currency_2 = await CurrencyDAO.get_currency_or_none(
                currency=currency_2, db_session=db_session
            )
            if (not db_currency_1) or (not db_currency_2):
                return None

            query = select(cls.model).filter_by(currency_1_id=db_currency_1.id,
                                                currency_2_id=db_currency_2.id)
            result = await db_session.execute(query)
            rate = result.scalars().one_or_none()
            return rate
        except SQLAlchemyError as e:
            raise DatabaseException(f"Database exc: {e}") from e

    @classmethod
    async def update_rate(
        cls,
        db_rate: Rate,
        rate: float,
        db_session: AsyncSession
    ):
        db_rate.rate = rate
        try:
            await db_session.commit()
        except SQLAlchemyError as e:
            await db_session.rollback()
            raise DatabaseException(f"database exc: {e}") from e

        await db_session.refresh(db_rate)
        return db_rate

    @classmethod
    async def delete_rate(
        cls,
        rate: Rate,
        db_session: AsyncSession
    ):
        try:
            await db_session.delete(rate)
            await db_session.commit()
        except SQLAlchemyError as e:
            await db_session.rollback()
            raise DatabaseException(f"database exc: {e}") from e
        return {"message":
                "currency was deleted"}
