from typing import TypeVar, Generic, Optional, Type
from database import DB_SESSION
from sqlalchemy import select, delete
from sqlalchemy.exc import SQLAlchemyError

T = TypeVar("T")


class BaseDAO(Generic[T]):
    model: Type[T]

    @classmethod
    async def add(cls, db_session: DB_SESSION, **values) -> T:
        new_instance = cls.model(**values)
        db_session.add(new_instance)
        try:
            await db_session.commit()
        except SQLAlchemyError as e:
            await db_session.rollback()
            raise e
        await db_session.refresh(new_instance)
        return new_instance

    @classmethod
    async def find_all_by_filter(
        cls, db_session: DB_SESSION, **filter_by
            ) -> list[T]:
        query = select(cls.model).filter_by(**filter_by)
        result = await db_session.execute(query)
        result = list(result.scalars().all())
        return result

    @classmethod
    async def find_one_or_none(
        cls, db_session: DB_SESSION, **filter_by
            ) -> Optional[T]:
        query = select(cls.model).filter_by(**filter_by)
        result = await db_session.execute(query)
        result = result.scalars().one_or_none()
        return result

    @classmethod
    async def delete(
        cls, db_session: DB_SESSION, data_id: int
            ) -> dict[str, str]:
        query = delete(cls.model).filter_by(id=data_id)
        await db_session.execute(query)
        try:
            await db_session.commit()
        except SQLAlchemyError as e:
            await db_session.rollback()
            raise e
        return {
            "message": "Data was deleted"
        }
