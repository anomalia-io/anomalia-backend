import logging
from typing import Any, Dict, Optional

from .database import get_db_connection

logger = logging.getLogger("anomalia.i18n")

SUPPORTED_LANGUAGES: Dict[str, str] = {"en": "English", "es": "Español"}
PROMPT_LANGUAGES: Dict[str, str] = {"en": "English", "es": "Spanish"}
DEFAULT_LANGUAGE = "en"

_STRINGS: Dict[str, Dict[str, str]] = {
    "email.test.subject": {
        "en": "Anomalia - SMTP test",
        "es": "Anomalia - Prueba de SMTP",
    },
    "email.test.body": {
        "en": "This is a test email sent from the Anomalia admin panel.",
        "es": "Este es un email de prueba enviado desde el panel de administracion de Anomalia.",
    },
    "email.alert.title": {"en": "Anomalia · Alert", "es": "Anomalía · Alerta"},
    "email.alert.summary": {"en": "What is happening", "es": "Qué está pasando"},
    "email.alert.root_cause": {"en": "Likely cause", "es": "Causa raíz"},
    "email.alert.checks": {"en": "What to check", "es": "Qué revisar"},
    "email.alert.source": {"en": "Source", "es": "Fuente"},
    "email.alert.view_source": {"en": "View source", "es": "Ver fuente"},
    "email.alert.footer": {
        "en": "Sent by Anomalia · Observability and AIOps",
        "es": "Enviado por Anomalía · Observabilidad y AIOps",
    },
    "email.alert.no_detail": {"en": "Alert without details.", "es": "Alerta sin detalle."},
    "email.alert.resolved": {
        "en": "The alert has been resolved.",
        "es": "La alerta se ha regularizado.",
    },
    "email.footer": {"en": "Anomalia", "es": "Anomalía"},
    "job.done.title": {"en": "Job completed: {job_type}", "es": "Trabajo completado: {job_type}"},
    "job.done.body": {
        "en": "Job {job_type} (ref {ref_id}) completed successfully.",
        "es": "El trabajo {job_type} (ref {ref_id}) finalizó correctamente.",
    },
    "job.tenant_created.body": {
        "en": "Tenant {ref_id} was created and provisioned successfully.",
        "es": "El tenant {ref_id} se creó y provisionó correctamente.",
    },
    "job.failed.title": {"en": "Job failed: {job_type}", "es": "Trabajo fallido: {job_type}"},
    "job.failed.body": {
        "en": "Job {job_type} (ref {ref_id}) failed",
        "es": "El trabajo {job_type} (ref {ref_id}) falló",
    },
    "job.backup_import.rollback": {
        "en": " The import was fully rolled back (database and infrastructure).",
        "es": " Se revirtió por completo la importación (base de datos e infraestructura).",
    },
    "job.tenant_create.rollback": {
        "en": " The tenant creation was rolled back.",
        "es": " Se revirtió el alta del tenant.",
    },
}


def normalize_language(value: Optional[str]) -> str:
    code = (value or "").strip().lower()
    return code if code in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE


def get_ui_language() -> str:
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT ui_language FROM system_settings ORDER BY id LIMIT 1;")
            row = cursor.fetchone()
            return normalize_language(row[0] if row and row[0] else DEFAULT_LANGUAGE)
        finally:
            cursor.close()
            conn.close()
    except Exception as exc:  # noqa: BLE001
        logger.warning("No se pudo leer ui_language (%s); se usa %s", exc, DEFAULT_LANGUAGE)
        return DEFAULT_LANGUAGE


def t(key: str, language: Optional[str] = None, **params: Any) -> str:
    lang = normalize_language(language or get_ui_language())
    entry = _STRINGS.get(key)
    if not entry:
        return key
    text = entry.get(lang) or entry[DEFAULT_LANGUAGE]
    for name, value in params.items():
        text = text.replace("{" + name + "}", str(value))
    return text
