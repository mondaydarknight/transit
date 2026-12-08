from http import HTTPStatus
import logging

from backend.api.routers.schemas import ErrorResponse
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError

logger = logging.getLogger(__name__)

INVALID_INPUT = ErrorResponse(code="INVALID_INPUT", message="Invalid request input")
INTERNAL_ERROR = ErrorResponse(code="INTERNAL_ERROR", message="Internal server error")

def register_exception_handlers(app: FastAPI) -> None:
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
        logger.error("unexpected API error",exc_info=exc)
        return JSONResponse(status_code=HTTPStatus.INTERNAL_SERVER_ERROR, content=INTERNAL_ERROR.dict())
