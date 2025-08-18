from __future__ import annotations

import smtplib
from email.message import EmailMessage
from typing import Iterable, Optional
from app.core.config import settings


class EmailSender:
    def __init__(self) -> None:
        self.host = settings.SMTP_HOST
        self.port = settings.SMTP_PORT
        self.user = settings.SMTP_USERNAME
        self.password = settings.SMTP_PASSWORD
        self.use_tls = settings.SMTP_USE_TLS
        self.from_email = settings.SMTP_FROM_EMAIL or (self.user or "no-reply@example.com")

    def send(
        self,
        to: list[str],
        subject: str,
        body: str,
        attachments: Optional[Iterable[tuple[str, bytes, str]]] = None,  # (filename, content, mime)
    ) -> None:
        if not self.host:
            raise RuntimeError("SMTP not configured")

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = self.from_email
        msg["To"] = ", ".join(to)
        msg.set_content(body)

        for att in (attachments or []):
            filename, content, mime = att
            main, _, sub = (mime or "application/octet-stream").partition("/")
            msg.add_attachment(content, maintype=main, subtype=sub, filename=filename)

        with smtplib.SMTP(self.host, self.port) as server:
            if self.use_tls:
                server.starttls()
            if self.user and self.password:
                server.login(self.user, self.password)
            server.send_message(msg)
