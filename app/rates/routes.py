from fastapi import APIRouter

from app.database import DB_SESSION
from app.rates.exceptions import (
    DatabaseException, ExternalServiceException)
from app.rates.service import RateService
from app.rates.schemas import (
    RateInsert, RateResponse,
    CurrencyBase, CurrencyEnum
)

router = APIRouter(prefix="/rates", tags=["Work with Rates"])


@router.post("/")
async def create_rate_manually(
    currency_2: CurrencyEnum,
    db_session: DB_SESSION,
    rate_insert: RateInsert,
    currency_1: CurrencyEnum = CurrencyEnum.USD,
):
    try:
        new_rate = await RateService.write_rate_manually(
            currency_1=CurrencyBase(name=currency_1.value),
            currency_2=CurrencyBase(name=currency_2.value),
            rate=rate_insert.rate,
            db_session=db_session
        )
    except DatabaseException as e:
        raise e
    except ExternalServiceException as e:
        raise e
    except Exception as e:
        raise Exception(f"Unexpected exception: {e}") from e
    return RateResponse.model_validate(new_rate)


@router.put("/{currency_2}")
async def update_rate(
    currency_2: CurrencyEnum,
    db_session: DB_SESSION,
    rate_insert: RateInsert,
    currency_1: CurrencyEnum = CurrencyEnum.USD,
):
    try:
        updated_rate = await RateService.write_rate_manually(
            currency_1=CurrencyBase(name=currency_1.value),
            currency_2=CurrencyBase(name=currency_2.value),
            rate=rate_insert.rate,
            db_session=db_session
        )
    except DatabaseException as e:
        raise e
    except ExternalServiceException as e:
        raise e
    except Exception as e:
        raise Exception("Unexpected exception: {e}") from e
    return RateResponse.model_validate(updated_rate)


@router.get("/")
async def get_all_rates_for_currency(
    db_session: DB_SESSION,
    currency_1: CurrencyEnum = CurrencyEnum.USD
) -> list[RateResponse]:
    try:
        rates = await RateService.find_all_rates(
            currency_1=CurrencyBase(name=currency_1.value),
            db_session=db_session
        )

        response_rates = [RateResponse.model_validate(rate) for rate in rates]
    except DatabaseException as e:
        raise e
    except ExternalServiceException as e:
        raise e
    except Exception as e:
        raise Exception(f"Unexpected exception: {e}") from e
    return response_rates


@router.get("/{currency_2}")
async def get_one_rate_for_currency(
    currency_2: CurrencyEnum,
    db_session: DB_SESSION,
    currency_1: CurrencyEnum = CurrencyEnum.USD
) -> RateResponse:
    try:
        rate = await RateService.find_one_rate(
            currency_1=CurrencyBase(name=currency_1.value),
            currency_2=CurrencyBase(name=currency_2.value),
            db_session=db_session
        )
        response_rate = RateResponse.model_validate(rate)
    except (
        DatabaseException,
        ExternalServiceException
    ) as e:
        raise e
    except Exception as e:
        raise Exception(f"Unexpected: {e}") from e
    return response_rate


@router.delete("/{currency_2}")
async def delete_rate(
    currency_2: CurrencyEnum,
    db_session: DB_SESSION,
    currency_1: CurrencyEnum = CurrencyEnum.USD
):
    try:
        message = await RateService.delete_rate(
            currency_1=CurrencyBase(name=currency_1.value),
            currency_2=CurrencyBase(name=currency_2.value),
            db_session=db_session
        )
    except (
        DatabaseException,
        ExternalServiceException
    ) as e:
        raise e
    except Exception as e:
        raise Exception(f"Unexpected: {e}") from e
    return message
