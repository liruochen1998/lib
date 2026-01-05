"""Reusable SMTP email helper."""
from __future__ import annotations

import mimetypes
import smtplib
from dataclasses import dataclass
from email.message import EmailMessage
from pathlib import Path
from typing import Iterable, List, Optional


@dataclass
class SMTPSettings:
    host: str
    port: int
    username: str
    password: str
    sender: str
    recipients: List[str]

    def validate(self) -> None:
        if not self.host:
            raise ValueError("SMTP host is required")
        if not self.port:
            raise ValueError("SMTP port is required")
        if not self.username:
            raise ValueError("SMTP username is required")
        if not self.password:
            raise ValueError("SMTP password is required")
        if not self.sender:
            raise ValueError("Sender email is required")
        if not self.recipients:
            raise ValueError("At least one recipient is required")


def build_text_email(
    subject: str,
    body: str,
    sender: str,
    recipients: Iterable[str],
) -> EmailMessage:
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = sender
    message["To"] = ", ".join(recipients)
    message.set_content(body)
    return message


def build_email_message(
    subject: str,
    body_text: str,
    sender: str,
    recipients: Iterable[str],
    body_html: Optional[str] = None,
    attachments: Optional[Iterable[Path]] = None,
) -> EmailMessage:
    message = build_text_email(subject, body_text, sender, recipients)
    if body_html:
        message.add_alternative(body_html, subtype="html")
    for attachment in attachments or []:
        _attach_file(message, attachment)
    return message


def send_text_email(settings: SMTPSettings, subject: str, body: str) -> None:
    """Send a plaintext email using the provided SMTP settings."""
    settings.validate()
    message = build_text_email(subject, body, settings.sender, settings.recipients)

    with smtplib.SMTP(settings.host, settings.port, timeout=30) as server:
        server.starttls()
        server.login(settings.username, settings.password)
        server.send_message(message)


def send_email(
    settings: SMTPSettings,
    subject: str,
    body_text: str,
    body_html: Optional[str] = None,
    attachments: Optional[Iterable[Path]] = None,
) -> None:
    """Send an email with optional HTML and attachments."""
    settings.validate()
    message = build_email_message(
        subject,
        body_text,
        settings.sender,
        settings.recipients,
        body_html=body_html,
        attachments=attachments,
    )

    with smtplib.SMTP(settings.host, settings.port, timeout=30) as server:
        server.starttls()
        server.login(settings.username, settings.password)
        server.send_message(message)


def _attach_file(message: EmailMessage, path: Path) -> None:
    if not path.exists():
        return
    mime_type, _ = mimetypes.guess_type(path.name)
    if mime_type:
        maintype, subtype = mime_type.split("/", 1)
    else:
        maintype, subtype = "application", "octet-stream"
    message.add_attachment(path.read_bytes(), maintype=maintype, subtype=subtype, filename=path.name)
