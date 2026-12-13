"""JWT inspector: decode header and payload, flag common weaknesses."""

import base64
import json
from datetime import datetime, timezone


def _b64url_decode(part):
    part = part.strip()
    padded = part + "=" * (-len(part) % 4)
    return base64.urlsafe_b64decode(padded.encode("ascii"))


def _render_claims(payload):
    out = {}
    for key, value in payload.items():
        if key in ("exp", "iat", "nbf") and isinstance(value, (int, float)):
            try:
                moment = datetime.fromtimestamp(value, tz=timezone.utc)
                out[key] = f"{value} ({moment.strftime('%Y-%m-%d %H:%M UTC')})"
            except Exception:
                out[key] = value
        else:
            out[key] = value
    return out


def inspect_jwt(token):
    token = (token or "").strip()
    if token.lower().startswith("bearer "):
        token = token[7:].strip()
    parts = token.split(".")
    if len(parts) != 3:
        return {"error": "A JWT has 3 parts separated by dots."}

    try:
        header = json.loads(_b64url_decode(parts[0]))
        payload = json.loads(_b64url_decode(parts[1]))
    except Exception as exc:
        return {"error": f"Cannot decode token: {exc}"}

    issues = []
    alg = str(header.get("alg", "")).upper()
    if alg in ("NONE", ""):
        issues.append("Algorithm is 'none'. Anyone can forge the token.")
    if alg.startswith("HS"):
        issues.append("HMAC (HS*) needs a strong secret. Weak secrets are crackable offline.")
    if alg == "RS256" and "jku" in header:
        issues.append("'jku' header present. Check that the key URL is allow-listed.")
    if "kid" in header:
        issues.append("'kid' header present. Check for path traversal and injection.")

    now = datetime.now(timezone.utc).timestamp()
    exp = payload.get("exp")
    if isinstance(exp, (int, float)):
        if exp < now:
            issues.append("Token is EXPIRED.")
    else:
        issues.append("No 'exp' claim. The token never expires.")

    if "nbf" in payload and isinstance(payload["nbf"], (int, float)) and payload["nbf"] > now:
        issues.append("Token is not valid yet ('nbf' is in the future).")

    sensitive = [k for k in ("password", "secret", "ssn", "credit_card", "api_key")
                 if k in payload]
    if sensitive:
        issues.append("Sensitive data inside the payload: " + ", ".join(sensitive)
                      + ". The payload is not encrypted.")

    return {
        "header": header,
        "payload": _render_claims(payload),
        "raw_payload": payload,
        "issues": issues,
        "algorithm": alg or "unknown",
        "signature_present": bool(parts[2]),
        "expired": isinstance(exp, (int, float)) and exp < now,
    }
