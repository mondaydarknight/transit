from http import HTTPStatus
import logging

from backend.api.routers.schemas import ErrorResponse
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from backend.application.errors import (
    AppError,
    BlockNotFound,
    InvalidBlockEdgeIDs,
    InvalidVehicleID,
    VehicleScheduleNotFound,
    VehicleTimeOverlap,
)
from backend.domain.errors import (
    BatteryExhausted,
    BlockInterlocking,
    BlockOccupancy,
    DomainError,
    LocationDiscontinuity,
    PastTimeNotAllowed,
    VehicleScheduleExpired,
)

logger = logging.getLogger(__name__)

APP_STATUS: dict[type[Exception], HTTPStatus] = {
    BlockNotFound: HTTPStatus.NOT_FOUND,
    VehicleScheduleNotFound: HTTPStatus.NOT_FOUND,
    InvalidVehicleID: HTTPStatus.BAD_REQUEST,
    InvalidBlockEdgeIDs: HTTPStatus.BAD_REQUEST,
    LocationDiscontinuity: HTTPStatus.UNPROCESSABLE_ENTITY,
    BlockOccupancy: HTTPStatus.UNPROCESSABLE_ENTITY,
    BlockInterlocking: HTTPStatus.UNPROCESSABLE_ENTITY,
    BatteryExhausted: HTTPStatus.UNPROCESSABLE_ENTITY,
    PastTimeNotAllowed: HTTPStatus.UNPROCESSABLE_ENTITY,
    VehicleScheduleExpired: HTTPStatus.UNPROCESSABLE_ENTITY,
    VehicleTimeOverlap: HTTPStatus.UNPROCESSABLE_ENTITY,
}

INVALID_INPUT = ErrorResponse(code="INVALID_INPUT", message="Invalid request input")
INTERNAL_ERROR = ErrorResponse(code="INTERNAL_ERROR", message="Internal server error")

def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        status_code = APP_STATUS.get(type(exc), HTTPStatus.INTERNAL_SERVER_ERROR)
        logger.error("application error", exc_info=exc)
        return JSONResponse(
            status_code=status_code,
            content={"code": exc.code, "message": exc.message},
        )

    @app.exception_handler(DomainError)
    async def handle_domain_error(request: Request, exc: DomainError) -> JSONResponse:
        status_code = APP_STATUS.get(type(exc), HTTPStatus.UNPROCESSABLE_ENTITY)
        logger.info("domain rule rejected request: %s", exc.code)
        return JSONResponse(
            status_code=status_code,
            content={"code": exc.code, "message": exc.message},
        )

    @app.exception_handler(RequestValidationError)
    async def handle_request_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        logger.info("invalid request input: %s", exc.errors())
        return JSONResponse(status_code=HTTPStatus.BAD_REQUEST, content=INVALID_INPUT.dict())

    @app.exception_handler(ValidationError)
    async def handle_pydantic_error(
        request: Request, exc: ValidationError
    ) -> JSONResponse:
        logger.info("invalid request input: %s", exc.errors())
        return JSONResponse(status_code=HTTPStatus.BAD_REQUEST, content=INVALID_INPUT.dict())

    @app.exception_handler(Exception)
    async def handle_unexpected_error(
        request: Request, exc: Exception
    ) -> JSONResponse:
        logger.error("unexpected API error", exc_info=exc)
        return JSONResponse(status_code=HTTPStatus.INTERNAL_SERVER_ERROR, content=INTERNAL_ERROR.dict())
