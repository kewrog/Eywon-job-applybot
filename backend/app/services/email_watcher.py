from __future__ import annotations
import imaplib
import email
from typing import List

from app.core.config import settings


class EmailWatcher:
    def __init__(self):
        self.host = settings.SMTP_HOST or ''
        self.username = settings.SMTP_USERNAME or ''
        self.password = settings.SMTP_PASSWORD or ''

    def fetch_recent_subjects(self, limit: int = 50) -> List[str]:
        # Placeholder: using IMAP via SMTP_* settings for demo simplicity
        if not self.host or not self.username or not self.password:
            return []
        try:
            mail = imaplib.IMAP4_SSL(self.host)
            mail.login(self.username, self.password)
            mail.select('inbox')
            result, data = mail.search(None, 'ALL')
            ids = data[0].split()[-limit:]
            subjects = []
            for i in ids:
                res, msg_data = mail.fetch(i, '(RFC822)')
                msg = email.message_from_bytes(msg_data[0][1])
                subjects.append(msg.get('Subject', ''))
            mail.close()
            mail.logout()
            return subjects
        except Exception:
            return []

