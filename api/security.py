"""Optional bearerless API-key checks for write/admin operations.

Keys must be configured in environment; empty keys do not grant access.
This is a deliberately small demo auth layer, not end-user IAM.
"""
import hmac
import os
from fastapi import Header, HTTPException


def _check(header_value: str | None, environment_key: str):
    expected = os.getenv(environment_key, "")
    if not expected or not header_value or not hmac.compare_digest(header_value, expected):
        raise HTTPException(status_code=403, detail="Write operation disabled or invalid API key")


def require_admin(x_admin_key: str | None = Header(default=None)):
    _check(x_admin_key, "ADMIN_API_KEY")


def require_event_key(x_event_key: str | None = Header(default=None)):
    _check(x_event_key, "EVENT_API_KEY")
