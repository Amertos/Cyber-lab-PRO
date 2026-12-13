"""Local two-factor (TOTP) code generator.

Implements RFC 6238 with the standard library only. Nothing leaves the
computer and no account is needed.
"""

import base64
import hashlib
import hmac
import struct
import time
from urllib.parse import parse_qs, urlparse

PERIOD = 30
DIGITS = 6


class TotpError(ValueError):
    """Raised when the secret cannot be used."""


def parse_secret(value):
    """Return the Base32 key bytes. Accepts a secret or an otpauth:// link."""
    text = (value or "").strip()
    if not text:
        raise TotpError("Enter a secret key or an otpauth:// link.")
    if text.lower().startswith("otpauth://"):
        query = parse_qs(urlparse(text).query)
        text = (query.get("secret") or [""])[0]
        if not text:
            raise TotpError("The otpauth link has no secret= value.")
    text = text.replace(" ", "").replace("-", "").upper().rstrip("=")
    if not text:
        raise TotpError("The secret is empty.")
    padding = "=" * ((8 - len(text) % 8) % 8)
    try:
        return base64.b32decode(text + padding, casefold=True)
    except Exception:
        raise TotpError("This is not a valid Base32 secret.")


def generate(secret, timestamp=None, digits=DIGITS, period=PERIOD):
    """Return the current one-time code as a zero-padded string."""
    key = parse_secret(secret)
    counter = int((timestamp if timestamp is not None else time.time()) // period)
    digest = hmac.new(key, struct.pack(">Q", counter), hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    value = struct.unpack(">I", digest[offset:offset + 4])[0] & 0x7FFFFFFF
    return str(value % (10 ** digits)).zfill(digits)


def seconds_left(period=PERIOD, timestamp=None):
    """Seconds until the current code expires."""
    now = timestamp if timestamp is not None else time.time()
    return int(period - (now % period))
