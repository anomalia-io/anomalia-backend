from app.routers.webhook_router import _persist_alerts


class FakeCursor:
    def __init__(self):
        self.calls = []
        self.rowcount = 0
        self._fetchone = []

    def execute(self, query, params=None):
        self.calls.append((query, params))
        q = " ".join(query.split())
        if q.startswith("SELECT id FROM tenants"):
            self._fetchone.append((7,))
        elif "RETURNING id, (xmax = 0) AS inserted, ai_summary" in q:
            self._fetchone.append((101, True, None))
        elif q.startswith("UPDATE alert_history") and "status = 'firing'" in q:
            self.rowcount = 1
        elif q.startswith("SELECT id FROM alert_history"):
            self._fetchone.append((55,))
        else:
            self.rowcount = 0

    def fetchone(self):
        return self._fetchone.pop(0) if self._fetchone else None

    def close(self):
        return None


class FakeConn:
    def __init__(self, cursor):
        self._cursor = cursor
        self.committed = False

    def cursor(self):
        return self._cursor

    def commit(self):
        self.committed = True

    def rollback(self):
        return None

    def close(self):
        return None


def test_persist_alerts_uses_per_alert_status(monkeypatch):
    cursor = FakeCursor()
    conn = FakeConn(cursor)
    monkeypatch.setattr("app.routers.webhook_router.get_db_connection", lambda: conn)

    processed = _persist_alerts(
        [
            {
                "fingerprint": "fp-fire",
                "status": "firing",
                "labels": {"alertname": "A", "tenant_id": "7"},
                "annotations": {"summary": "firing"},
                "startsAt": "2026-01-01T00:00:00Z",
                "endsAt": "0001-01-01T00:00:00Z",
            },
            {
                "fingerprint": "fp-res",
                "status": "resolved",
                "labels": {"alertname": "B", "tenant_id": "7"},
                "annotations": {"summary": "resolved"},
                "startsAt": "2026-01-01T00:00:00Z",
                "endsAt": "2026-01-01T01:00:00Z",
            },
        ],
        "firing",
    )

    assert [p["status"] for p in processed] == ["firing", "resolved"]
    assert processed[0]["queued"] == "alert_analyze"
    assert processed[1]["queued"] == "alert_resolved"
    insert_calls = [q for q, _ in cursor.calls if "INSERT INTO alert_history" in q]
    update_calls = [q for q, _ in cursor.calls if "UPDATE alert_history" in q and "status = 'resolved'" in q]
    assert len(insert_calls) == 1
    assert len(update_calls) == 1
    assert conn.committed
