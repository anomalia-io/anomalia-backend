from app.workers.alerts_worker import AlertWorker


class FakeCursor:
    def __init__(self, rows):
        self.rows = rows
        self.calls = []
        self.rowcount = 0
        self._fetchone = []

    def execute(self, query, params=None):
        self.calls.append((" ".join(query.split()), params))
        q = " ".join(query.split())
        if q.startswith("UPDATE alert_history"):
            self.rowcount = 1
        elif q.startswith("SELECT id, tenant_id, fingerprint"):
            pass

    def fetchall(self):
        return self.rows

    def fetchone(self):
        if self._fetchone:
            return self._fetchone.pop(0)
        return None

    def close(self):
        return None


class FakeConn:
    def __init__(self, cursor):
        self.cursor_obj = cursor
        self.committed = False
        self.rolled_back = False

    def cursor(self):
        return self.cursor_obj

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True

    def close(self):
        return None


def test_reconcile_closes_orphan_firing_alert(monkeypatch):
    cursor = FakeCursor([(10, 7, "fp-orphan")])
    conn = FakeConn(cursor)
    monkeypatch.setattr("app.workers.alerts_worker.get_db_connection", lambda: conn)
    monkeypatch.setattr(AlertWorker, "_fetch_alertmanager_active_alerts", staticmethod(lambda: []))
    enqueued = []
    monkeypatch.setattr(
        "app.workers.base.enqueue_job_tx",
        lambda cur, job_type, ref_id, payload=None, timeout_seconds=None: enqueued.append((job_type, ref_id, payload)),
    )

    result = AlertWorker._reconcile_with_alertmanager()

    assert result["status"] == "ok"
    assert result["closed"] == 1
    assert enqueued == [("alert_resolved", 10, {"tenant_id": 7, "source": "reconcile"})]
    assert conn.committed


def test_reconcile_keeps_active_alert(monkeypatch):
    cursor = FakeCursor([(10, 7, "fp-active")])
    conn = FakeConn(cursor)
    monkeypatch.setattr("app.workers.alerts_worker.get_db_connection", lambda: conn)
    monkeypatch.setattr(
        AlertWorker,
        "_fetch_alertmanager_active_alerts",
        staticmethod(lambda: [{"fingerprint": "fp-active", "tenant_id": "7"}]),
    )
    monkeypatch.setattr("app.workers.base.enqueue_job_tx", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no enqueue")))

    result = AlertWorker._reconcile_with_alertmanager()

    assert result["closed"] == 0
    updates = [q for q, _ in cursor.calls if q.startswith("UPDATE alert_history")]
    assert not updates


def test_reconcile_fail_open_when_alertmanager_unreachable(monkeypatch):
    monkeypatch.setattr(AlertWorker, "_fetch_alertmanager_active_alerts", staticmethod(lambda: None))
    monkeypatch.setattr(
        "app.workers.alerts_worker.get_db_connection",
        lambda: (_ for _ in ()).throw(AssertionError("db should not be used")),
    )

    result = AlertWorker._reconcile_with_alertmanager()

    assert result == {"status": "skipped", "reason": "alertmanager_unreachable"}
