"""Guess the algorithm behind a hash value. Works offline."""

import re

HEX = re.compile(r"^[0-9a-f]+$", re.IGNORECASE)


def _entry(name, confidence, note):
    return {"name": name, "confidence": confidence, "note": note}


def identify(value):
    """Return candidate algorithms for a hash string."""
    text = (value or "").strip()
    if not text:
        return {"error": "Paste a hash value first."}

    lower = text.lower()
    if lower.startswith("$argon2"):
        kind = lower.split("$")[1] if "$" in lower else "argon2"
        return {"value": text, "length": len(text), "candidates": [
            _entry(kind.upper(), "high", "Modern password hash. Store with a random salt."),
        ], "notes": []}

    prefixes = {
        "$2a$": ("bcrypt", "high", "Cost factor is the number after the second $."),
        "$2b$": ("bcrypt", "high", "Cost factor is the number after the second $."),
        "$2y$": ("bcrypt", "high", "PHP variant of bcrypt."),
        "$6$": ("sha512crypt", "high", "Linux /etc/shadow format, 5000 rounds by default."),
        "$5$": ("sha256crypt", "high", "Linux /etc/shadow format."),
        "$1$": ("md5crypt", "high", "Old and weak. Replace it with bcrypt or Argon2."),
        "$y$": ("yescrypt", "high", "Modern Linux format. Good choice."),
        "{ssha}": ("SSHA", "high", "Salted SHA-1, used by some LDAP servers."),
    }
    for prefix, (name, confidence, note) in prefixes.items():
        if lower.startswith(prefix):
            return {"value": text, "length": len(text),
                    "candidates": [_entry(name, confidence, note)], "notes": []}

    if text.startswith("*") and HEX.match(text[1:]) and len(text) == 41:
        return {"value": text, "length": len(text), "candidates": [
            _entry("MySQL 4.1+", "high", "The real value is the 40 hex characters after *."),
        ], "notes": []}

    if not HEX.match(text):
        notes = []
        if text.isdigit():
            notes.append("Only digits. This looks like a PIN, not a hash.")
        else:
            notes.append("Not plain hex. Check the format, or decode it first.")
        return {"value": text, "length": len(text), "candidates": [], "notes": notes}

    length = len(text)
    table = {
        8: [("CRC32", "high", "Checksum, not a security hash.")],
        16: [("MySQL 3.23 / DES", "medium", "Truncated or old MySQL hash.")],
        32: [("MD5", "medium", "Unsalted MD5 is fast to crack."),
             ("NTLM", "medium", "Windows password hash, also unsalted."),
             ("MD4", "low", "Rare today.")],
        40: [("SHA-1", "medium", "Deprecated for signatures and passwords."),
             ("MySQL 4.1+ (inner part)", "low", "Usually stored with a leading *.")],
        56: [("SHA-224", "medium", "SHA-2 family.")],
        64: [("SHA-256", "medium", "Very common. Fine for files, weak for passwords."),
             ("SHA3-256", "low", "Different algorithm with the same length."),
             ("BLAKE2s-256", "low", "Modern and fast.")],
        96: [("SHA-384", "medium", "SHA-2 family.")],
        128: [("SHA-512", "medium", "SHA-2 family."),
              ("SHA3-512", "low", "Same length, different algorithm."),
              ("BLAKE2b-512", "low", "Modern and fast."),
              ("Whirlpool", "low", "Rare today.")],
    }
    candidates = [_entry(name, confidence, note)
                  for name, confidence, note in table.get(length, [])]
    notes = []
    if not candidates:
        notes.append(f"{length} hex characters does not match a common hash length.")
    elif length in (32, 40, 64, 128):
        notes.append("Length alone cannot tell these apart. Use the context or test a known input.")
    return {"value": text, "length": length, "candidates": candidates, "notes": notes}


def digest_hex(name, text):
    """Helper for the UI: compute a sample digest to compare against."""
    import hashlib
    key = (name or "").lower().replace("-", "")
    if key not in hashlib.algorithms_available:
        return None
    return hashlib.new(key, text.encode("utf-8", "replace")).hexdigest()
