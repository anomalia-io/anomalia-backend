import hashlib

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.routers import settings_router


def _client() -> TestClient:
    app = FastAPI()
    app.include_router(settings_router.router)
    return TestClient(app)


def test_mobile_ca_available_and_hash(tmp_path, monkeypatch):
    pem = b"-----BEGIN CERTIFICATE-----\nMIIB\n-----END CERTIFICATE-----\n"
    (tmp_path / "ca.crt").write_bytes(pem)
    monkeypatch.setenv("ANOMALIA_EXTERNAL_CA_DIR", str(tmp_path))

    response = _client().get("/api/v1/settings/mobile-ca")

    assert response.status_code == 200
    assert response.json() == {
        "available": True,
        "ca_path": "/ca.crt",
        "ca_sha256": hashlib.sha256(pem).hexdigest(),
    }


def test_mobile_ca_unavailable_when_file_missing(tmp_path, monkeypatch):
    monkeypatch.setenv("ANOMALIA_EXTERNAL_CA_DIR", str(tmp_path))

    response = _client().get("/api/v1/settings/mobile-ca")

    assert response.status_code == 200
    assert response.json() == {
        "available": False,
        "ca_path": "/ca.crt",
        "ca_sha256": None,
    }


def test_mobile_ca_unavailable_when_unreadable(tmp_path, monkeypatch):
    (tmp_path / "ca.crt").mkdir()
    monkeypatch.setenv("ANOMALIA_EXTERNAL_CA_DIR", str(tmp_path))

    response = _client().get("/api/v1/settings/mobile-ca")

    assert response.status_code == 200
    assert response.json()["available"] is False
    assert response.json()["ca_sha256"] is None
