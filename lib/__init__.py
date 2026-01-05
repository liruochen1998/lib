"""Shared utilities for automation tooling."""

from .email_utils import SMTPSettings, build_email_message, build_text_email, send_email, send_text_email

__all__ = [
    "SMTPSettings",
    "build_email_message",
    "build_text_email",
    "send_email",
    "send_text_email",
]
