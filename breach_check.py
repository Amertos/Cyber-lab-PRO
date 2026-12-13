"""Password breach check with the k-anonymity range API.

Only the first 5 characters of the SHA-1 hash leave this computer.
The service never sees the password or the full hash.
"""

import hashlib

import requests


def check_password(password, timeout=10):
    password = password or ""
    if not password:
        return {"error": "Enter a password."}

    digest = hashlib.sha1(password.encode("utf-8")).hexdigest().upper()
    prefix, suffix = digest[:5], digest[5:]

    try:
        response = requests.get(
            f"https://api.pwnedpasswords.com/range/{prefix}",
            headers={"Add-Padding": "true", "User-Agent": "CyberLabPRO/2.1"},
            timeout=timeout,
        )
        response.raise_for_status()
    except Exception as exc:
        return {"error": f"Breach service is not reachable: {exc}"}

    count = 0
    for line in response.text.splitlines():
        parts = line.strip().split(":")
        if len(parts) == 2 and parts[0].upper() == suffix:
            try:
                count = int(parts[1])
            except ValueError:
                count = 0
            break

    return {
        "breached": count > 0,
        "count": count,
        "prefix": prefix,
        "note": ("Only the first 5 characters of the hash were sent. "
                 "This is the k-anonymity model."),
    }
