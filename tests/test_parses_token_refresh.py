"""Refresco periódico del token de servicio de los datasources de Parses (spec 008)."""

import pytest

from app import parses_provisioner as pp


class _Response:
    def __init__(self, status_code=200, payload=None, text=""):
        self.status_code = status_code
        self._payload = payload
        self.text = text

    def json(self):
        if self._payload is None:
            raise ValueError("respuesta sin JSON")
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")


class _FakeClient:
    def __init__(self, get_response, put_response=None):
        self.get_response = get_response
        self.put_response = put_response or _Response(200)
        self.get_url = None
        self.puts = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def get(self, url):
        self.get_url = url
        return self.get_response

    def put(self, url, json=None):
        self.puts.append((url, json))
        return self.put_response


def _tenant():
    return {
        "tenant_id": 1,
        "slug": "metrics",
        "name": "METRICS",
        "type": "metrics",
        "display_name": "METRICS",
        "is_internal": True,
        "kind": "VictoriaMetrics",
        "read_url": "http://victoria:8428",
        "scoping": "account",
        "account_id": 0,
        "project_id": 0,
        "org_id": None,
    }


def _datasource():
    return {
        "kind": "Datasource",
        "metadata": {"name": "ds-metrics", "project": "anomalia-tenant-metrics"},
        "spec": {
            "default": True,
            "plugin": {
                "kind": "PrometheusDatasource",
                "spec": {
                    "proxy": {
                        "kind": "HTTPProxy",
                        "spec": {
                            "url": "https://anomalia_gw_tls:8443/api/v1/parses/datasources/1",
                            "headers": {"X-Anomalia-Token": "Bearer viejo"},
                            "secret": "anomalia-proxy-ca",
                        },
                    }
                },
            },
        },
    }


def test_refresh_replaces_only_the_token(monkeypatch):
    payload = _datasource()
    fake = _FakeClient(_Response(200, payload))
    monkeypatch.setattr(pp, "tenant_datasource_row", lambda tenant_id: _tenant())
    monkeypatch.setattr(pp, "mint_tenant_parses_token", lambda tenant_id: "nuevo-token")
    monkeypatch.setattr(pp.httpx, "Client", lambda timeout: fake)
    monkeypatch.setattr(
        pp,
        "provision_tenant_parses",
        lambda tenant_id: pytest.fail("no debe provisionar si puede refrescar"),
    )

    result = pp.refresh_tenant_parses_token(1)

    expected_url = (
        f"{pp.PARSES_API_URL}/projects/anomalia-tenant-metrics/datasources/ds-metrics"
    )
    assert result == {
        "tenant_id": 1,
        "project": "anomalia-tenant-metrics",
        "datasource": "ds-metrics",
        "refreshed": True,
    }
    assert fake.get_url == expected_url
    assert len(fake.puts) == 1

    put_url, put_payload = fake.puts[0]
    assert put_url == expected_url
    proxy = put_payload["spec"]["plugin"]["spec"]["proxy"]["spec"]
    assert proxy["headers"]["X-Anomalia-Token"] == "Bearer nuevo-token"
    assert proxy["url"] == "https://anomalia_gw_tls:8443/api/v1/parses/datasources/1"
    assert proxy["secret"] == "anomalia-proxy-ca"
    assert put_payload["spec"]["default"] is True
    assert put_payload["metadata"]["name"] == "ds-metrics"


def test_refresh_falls_back_when_datasource_is_missing(monkeypatch):
    fake = _FakeClient(_Response(404, {"message": "document not found"}))
    provisioned = []
    monkeypatch.setattr(pp, "tenant_datasource_row", lambda tenant_id: _tenant())
    monkeypatch.setattr(pp, "mint_tenant_parses_token", lambda tenant_id: "nuevo-token")
    monkeypatch.setattr(pp.httpx, "Client", lambda timeout: fake)
    monkeypatch.setattr(
        pp,
        "provision_tenant_parses",
        lambda tenant_id: provisioned.append(tenant_id) or {"ok": True},
    )

    result = pp.refresh_tenant_parses_token(1)

    assert result["refreshed"] is False
    assert result["fallback"] is True
    assert result["provisioning"] == {"ok": True}
    assert provisioned == [1]
    assert fake.puts == []


def test_refresh_falls_back_on_unexpected_payload(monkeypatch):
    fake = _FakeClient(_Response(200, {"kind": "Datasource"}))
    provisioned = []
    monkeypatch.setattr(pp, "tenant_datasource_row", lambda tenant_id: _tenant())
    monkeypatch.setattr(pp, "mint_tenant_parses_token", lambda tenant_id: "nuevo-token")
    monkeypatch.setattr(pp.httpx, "Client", lambda timeout: fake)
    monkeypatch.setattr(
        pp,
        "provision_tenant_parses",
        lambda tenant_id: provisioned.append(tenant_id) or {"ok": True},
    )

    result = pp.refresh_tenant_parses_token(1)

    assert result["refreshed"] is False
    assert result["fallback"] is True
    assert provisioned == [1]
    assert fake.puts == []


def test_refresh_all_continues_after_one_tenant_fails(monkeypatch):
    monkeypatch.setattr(pp, "active_tenant_ids", lambda: [1, 2])

    def fake_refresh(tenant_id):
        if tenant_id == 1:
            raise RuntimeError("boom")
        return {"tenant_id": tenant_id, "refreshed": True}

    monkeypatch.setattr(pp, "refresh_tenant_parses_token", fake_refresh)

    results = pp.refresh_all_tenant_parses_tokens()

    assert len(results) == 2
    assert results[0]["tenant_id"] == 1
    assert results[0]["refreshed"] is False
    assert "boom" in results[0]["error"]
    assert results[1] == {"tenant_id": 2, "refreshed": True}


def test_refresh_interval_is_smaller_than_token_ttl():
    assert 0 < pp.PARSES_PROXY_TOKEN_REFRESH_SECONDS < pp.PARSES_PROXY_TOKEN_TTL_SECONDS
