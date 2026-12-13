"""TLS/SSL certificate and protocol checker using the standard library."""

import socket
import ssl
from datetime import datetime, timezone


def _name_to_text(name):
    parts = []
    for rdn in name or []:
        for key, value in rdn:
            parts.append(f"{key}={value}")
    return ", ".join(parts)


def check_tls(host, port=443, timeout=6):
    host = (host or "").strip().lower()
    for prefix in ("https://", "http://"):
        if host.startswith(prefix):
            host = host[len(prefix):]
    host = host.split("/")[0].split(":")[0]
    if not host:
        return {"error": "Enter a host name."}

    ctx = ssl.create_default_context()
    ctx.check_hostname = True
    ctx.verify_mode = ssl.CERT_REQUIRED

    try:
        with socket.create_connection((host, port), timeout=timeout) as raw:
            with ctx.wrap_socket(raw, server_hostname=host) as tls:
                cert = tls.getpeercert()
                cipher = tls.cipher()
                version = tls.version()
    except ssl.SSLCertVerificationError as exc:
        return {"error": f"Certificate failed verification: {exc.verify_message}"}
    except Exception as exc:
        return {"error": f"TLS handshake failed: {exc}"}

    not_after = cert.get("notAfter")
    expires = datetime.strptime(not_after, "%b %d %H:%M:%S %Y GMT").replace(tzinfo=timezone.utc)
    days_left = (expires - datetime.now(timezone.utc)).days

    san = []
    for kind, value in cert.get("subjectAltName", []):
        if kind == "DNS":
            san.append(value)

    score = 100
    issues = []
    if days_left < 0:
        score -= 70
        issues.append("Certificate has expired.")
    elif days_left < 15:
        score -= 30
        issues.append(f"Certificate expires in {days_left} days.")
    elif days_left < 30:
        score -= 10
        issues.append("Certificate expires within 30 days.")
    if version in ("TLSv1", "TLSv1.1", "SSLv3"):
        score -= 40
        issues.append(f"Weak protocol: {version}.")
    if cipher and "RC4" in cipher[0]:
        score -= 20
        issues.append("Weak cipher suite.")

    return {
        "host": host,
        "port": port,
        "subject": _name_to_text(cert.get("subject")),
        "issuer": _name_to_text(cert.get("issuer")),
        "version": version,
        "cipher": cipher[0] if cipher else "unknown",
        "bits": cipher[2] if cipher else "?",
        "not_before": cert.get("notBefore"),
        "not_after": not_after,
        "days_left": days_left,
        "san": san,
        "score": max(score, 0),
        "issues": issues,
    }
