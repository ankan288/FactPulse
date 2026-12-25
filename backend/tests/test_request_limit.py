from fastapi import FastAPI
from fastapi.testclient import TestClient
from utils.request_limit import RequestLimit


def test_limit_preserves_health():
    app = FastAPI()
    app.add_middleware(RequestLimit, limit=1)
    with TestClient(app) as client:
        assert client.post("/test").status_code == 404
        result = client.post("/test")
        assert result.status_code == 429
        assert int(result.headers["Retry-After"]) > 0
        assert client.get("/test").status_code == 404
