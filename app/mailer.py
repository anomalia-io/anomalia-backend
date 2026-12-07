import asyncio
import logging
import os
import smtplib
import ssl
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Optional

from .database import get_db_connection
from .email_templates import LOGO_CID, plain_to_html
from .i18n import get_ui_language

logger = logging.getLogger("anomalia.mailer")

MAIL_TIMEOUT_SECONDS = int(os.getenv("MAIL_TIMEOUT_SECONDS", "15"))
LOGO_PATH = Path(__file__).resolve().parent.parent / "frontend" / "assets" / "images" / "logo-email.png"


class EmailNotConfiguredError(RuntimeError):
    """SMTP no configurado (falta ``smtp_host`` en ``system_settings``).

    Se distingue de un fallo de envío real para poder avisar de forma explícita
    (log WARNING + notificación a administradores) en lugar de un error genérico.
    """


def _get_smtp_config() -> dict:
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT smtp_host, smtp_port, smtp_username, smtp_password,
                   smtp_use_tls, smtp_from
            FROM system_settings ORDER BY id LIMIT 1;
            """
        )
        row = cursor.fetchone()
        if not row:
            return {}
        return {
            "host": row[0],
            "port": row[1],
            "username": row[2],
            "password": row[3],
            "use_tls": row[4],
            "from_addr": row[5],
        }
    finally:
        cursor.close()
        conn.close()


def _build_message(
    to_addr: str,
    subject: str,
    body: str,
    config: dict,
    html: Optional[str] = None,
    language: str = "en",
) -> MIMEMultipart:
    msg = MIMEMultipart("related")
    msg["From"] = config.get("from_addr", "") or config.get("username", "")
    msg["To"] = to_addr
    msg["Subject"] = subject

    alternatives = MIMEMultipart("alternative")
    alternatives.attach(MIMEText(body, "plain", "utf-8"))
    alternatives.attach(MIMEText(html or plain_to_html(subject, body, language), "html", "utf-8"))
    msg.attach(alternatives)

    if LOGO_PATH.is_file():
        logo = MIMEImage(LOGO_PATH.read_bytes(), _subtype="png")
        logo.add_header("Content-ID", f"<{LOGO_CID}>")
        logo.add_header("Content-Disposition", "inline", filename=LOGO_PATH.name)
        msg.attach(logo)
    return msg


def _send_email_sync(
    to_addr: str,
    subject: str,
    body: str,
    config: dict,
    timeout: int,
    html: Optional[str] = None,
    language: str = "en",
) -> None:
    host = config.get("host", "")
    port = int(config.get("port") or 587)
    username = config.get("username", "")
    password = config.get("password", "")
    use_tls = config.get("use_tls", True)
    from_addr = config.get("from_addr", "") or username

    if not host:
        raise EmailNotConfiguredError(
            "SMTP no configurado: falta smtp_host en system_settings."
        )

    msg = _build_message(to_addr, subject, body, config, html, language)

    if use_tls:
        context = ssl.create_default_context()
        with smtplib.SMTP(host, port, timeout=timeout) as server:
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            if username and password:
                server.login(username, password)
            server.sendmail(from_addr, [to_addr], msg.as_string())
    else:
        with smtplib.SMTP(host, port, timeout=timeout) as server:
            if username and password:
                server.login(username, password)
            server.sendmail(from_addr, [to_addr], msg.as_string())


async def send_email(
    to_addr: str,
    subject: str,
    body: str,
    timeout: Optional[int] = None,
    html: Optional[str] = None,
    language: Optional[str] = None,
) -> dict:
    config = await asyncio.to_thread(_get_smtp_config)
    effective_timeout = timeout if timeout is not None else MAIL_TIMEOUT_SECONDS
    effective_language = language or await asyncio.to_thread(get_ui_language)
    try:
        await asyncio.to_thread(
            _send_email_sync,
            to_addr,
            subject,
            body,
            config,
            effective_timeout,
            html,
            effective_language,
        )
    except Exception:
        # WARNING para que sea visible en `docker logs` (raíz en WARNING); el
        # error se propaga y el caller lo persiste en alert_history.email_error.
        logger.warning("Fallo al enviar email a %s: %s", to_addr, subject)
        raise
    logger.info("Email enviado a %s (%s)", to_addr, subject)
    return {"ok": True, "to": to_addr}


def is_email_configured() -> bool:
    """Indica si hay ``smtp_host`` configurado (sin abrir conexión SMTP)."""
    return bool(_get_smtp_config().get("host"))
