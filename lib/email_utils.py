"""Reusable SMTP email helper."""
from __future__ import annotations

import smtplib
from dataclasses import dataclass
from email.message import EmailMessage
from typing import Iterable, List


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


def send_text_email(settings: SMTPSettings, subject: str, body: str) -> None:
    """Send a plaintext email using the provided SMTP settings."""
    settings.validate()
    message = build_text_email(subject, body, settings.sender, settings.recipients)

    with smtplib.SMTP(settings.host, settings.port, timeout=30) as server:
        server.starttls()
        server.login(settings.username, settings.password)
        server.send_message(message)
