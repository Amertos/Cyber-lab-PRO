"""Encoding toolbox: Base64, Hex, URL, binary, ROT13 and reverse."""

import base64
import binascii
import codecs
import urllib.parse


def encode_b64(text):
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def decode_b64(text):
    try:
        return base64.b64decode(text.encode("ascii"), validate=False).decode("utf-8", "replace")
    except Exception:
        return "Error: Invalid Base64"


def encode_hex(text):
    return binascii.hexlify(text.encode("utf-8")).decode("ascii")


def decode_hex(text):
    try:
        return binascii.unhexlify(text.strip().encode("ascii")).decode("utf-8", "replace")
    except Exception:
        return "Error: Invalid Hex"


def encode_url(text):
    return urllib.parse.quote(text, safe="")


def decode_url(text):
    try:
        return urllib.parse.unquote(text)
    except Exception:
        return "Error: Invalid URL encoding"


def encode_binary(text):
    return " ".join(format(byte, "08b") for byte in text.encode("utf-8"))


def decode_binary(text):
    try:
        bits = text.replace(" ", "")
        if len(bits) % 8:
            return "Error: Binary length is not a multiple of 8"
        data = bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))
        return data.decode("utf-8", "replace")
    except Exception:
        return "Error: Invalid binary"


def rot13(text):
    return codecs.encode(text, "rot_13")


def reverse_text(text):
    return text[::-1]


def auto_decode(text):
    value = text.strip()
    if not value:
        return {"algo": "none", "result": ""}
    try:
        if all(ch in "01 " for ch in value) and len(value.replace(" ", "")) >= 8:
            return {"algo": "binary", "result": decode_binary(value)}
    except Exception:
        pass
    try:
        if value.startswith("%") or "%" in value[:80]:
            decoded = decode_url(value)
            if decoded != value:
                return {"algo": "url", "result": decoded}
    except Exception:
        pass
    try:
        decoded = decode_b64(value)
        if "Error" not in decoded and decoded.isprintable():
            return {"algo": "base64", "result": decoded}
    except Exception:
        pass
    try:
        if len(value) % 2 == 0 and all(c in "0123456789abcdefABCDEF" for c in value):
            decoded = decode_hex(value)
            if "Error" not in decoded:
                return {"algo": "hex", "result": decoded}
    except Exception:
        pass
    return {"algo": "rot13", "result": rot13(value)}
