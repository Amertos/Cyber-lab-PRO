"""Quick file triage: type by magic bytes, entropy and suspicious strings."""

import math
import os
import re

MAGIC = [
    (b"\x89PNG\r\n\x1a\n", "PNG image"),
    (b"\xff\xd8\xff", "JPEG image"),
    (b"GIF87a", "GIF image"),
    (b"GIF89a", "GIF image"),
    (b"%PDF-", "PDF document"),
    (b"PK\x03\x04", "ZIP archive / Office / JAR"),
    (b"\x1f\x8b", "GZIP archive"),
    (b"7z\xbc\xaf\x27\x1c", "7-Zip archive"),
    (b"Rar!\x1a\x07", "RAR archive"),
    (b"\x7fELF", "Linux ELF binary"),
    (b"MZ", "Windows PE executable"),
    (b"SQLite format 3", "SQLite database"),
    (b"\xca\xfe\xba\xbe", "Java class / Mach-O fat"),
    (b"\x00asm", "WebAssembly module"),
    (b"<!DOCTYPE html", "HTML document"),
    (b"<html", "HTML document"),
]

MARKERS = [
    b"cmd.exe", b"powershell", b"/bin/sh", b"/bin/bash",
    b"CreateRemoteThread", b"VirtualAlloc", b"WriteProcessMemory",
    b"eval(", b"<script", b"base64,", b"BEGIN RSA PRIVATE KEY",
    b"BEGIN OPENSSH PRIVATE KEY", b"AKIA", b"password=",
]

STRING_RE = re.compile(rb"[\x20-\x7e]{6,}")


def _entropy(data):
    if not data:
        return 0.0
    counts = [0] * 256
    for byte in data:
        counts[byte] += 1
    size = len(data)
    value = 0.0
    for count in counts:
        if count:
            probability = count / size
            value -= probability * math.log2(probability)
    return value


def inspect_file(path):
    path = os.path.abspath(path or "")
    if not os.path.isfile(path):
        return {"error": "Not a file."}

    size = os.path.getsize(path)
    try:
        with open(path, "rb") as handle:
            head = handle.read(64)
            handle.seek(0)
            sample = handle.read(1024 * 1024)
    except Exception as exc:
        return {"error": str(exc)}

    file_type = "Unknown binary"
    for signature, label in MAGIC:
        if head.startswith(signature):
            file_type = label
            break
    else:
        if head and all(32 <= byte < 127 or byte in (9, 10, 13) for byte in head[:200]):
            file_type = "Text / source file"

    entropy = _entropy(sample)
    if entropy > 7.2:
        verdict = "Very high entropy: encrypted, compressed or packed."
    elif entropy > 6.0:
        verdict = "High entropy: likely compressed or a compiled binary."
    elif entropy > 4.0:
        verdict = "Normal entropy: typical application data."
    else:
        verdict = "Low entropy: text or simple structured data."

    strings = STRING_RE.findall(sample)
    longest = max(strings, key=len).decode("ascii", "replace") if strings else ""
    markers = []
    for marker in MARKERS:
        if marker in sample:
            markers.append(marker.decode("ascii", "replace"))

    extension = os.path.splitext(path)[1].lower()
    masked = False
    if extension and file_type not in ("Unknown binary",) and extension in (
            ".jpg", ".jpeg", ".png", ".pdf", ".zip", ".exe", ".dll"):
        expected = {"jpg": "JPEG", "jpeg": "JPEG", "png": "PNG", "pdf": "PDF",
                    "zip": "ZIP", "exe": "PE", "dll": "PE"}
        masked = expected.get(extension.lstrip("."), "") not in file_type

    return {
        "path": path,
        "size": size,
        "type": file_type,
        "extension": extension or "none",
        "entropy": round(entropy, 3),
        "verdict": verdict,
        "strings": len(strings),
        "longest": longest[:120],
        "markers": markers,
        "masked": masked,
    }
