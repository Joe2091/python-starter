import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.errors import AppError, ConflictError, NotFoundError


@pytest.mark.parametrize(
    ("error", "status"),
    [
        (AppError("Not allowed"), 400),
        (NotFoundError("No such thing"), 404),
        (ConflictError("Already there"), 409),
    ],
)
def test_app_errors_become_json_responses(
    app: FastAPI, client: TestClient, error: AppError, status: int
) -> None:
    @app.get("/fail")
    def fail() -> None:
        raise error

    response = client.get("/fail")

    assert response.status_code == status
    assert response.json() == {"detail": error.message}


def test_unexpected_errors_hide_their_message(app: FastAPI, client: TestClient) -> None:
    @app.get("/crash")
    def crash() -> None:
        raise RuntimeError("secret internals")

    response = client.get("/crash")

    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error"}
