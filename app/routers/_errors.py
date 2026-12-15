from fastapi import HTTPException

from app.exceptions import DomainError


def to_http(exc: DomainError) -> HTTPException:
    return HTTPException(status_code=exc.status_code, detail=exc.detail)
