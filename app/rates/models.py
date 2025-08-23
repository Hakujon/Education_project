from sqlalchemy.orm import declared_attr, Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from app.database import Base
from app.database import int_pk, str_uniq, created_at, updated_at


class Currency(Base):
    @declared_attr.directive
    def __tablename__(self) -> str:
        return "currencies"

    id: Mapped[int_pk]
    currency_name: Mapped[str_uniq]


class Rate(Base):
    id: Mapped[int_pk]
    currency_1_id: Mapped[int] = mapped_column(
        ForeignKey("currencies.id")
    )
    currency_1: Mapped["Currency"] = relationship(
        back_populates="currency_name")
    currency_2_id: Mapped[int] = mapped_column(
        ForeignKey("currencies.id")
    )
    currency_2: Mapped["Currency"] = relationship(
        back_populates="currency_name")
    rate: Mapped[float]
    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]
