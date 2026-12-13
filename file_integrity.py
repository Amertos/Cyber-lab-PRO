"""File hashing, verification and saved baselines."""

import hashlib
import json
import os
import time

from core_profile import PROFILE_DIR

BASELINE_PATH = os.path.join(PROFILE_DIR, "baselines.json")
CHUNK = 1024 * 256


def hash_file(path):
    path = os.path.abspath(path or "")
    if not os.path.isfile(path):
        return {"error": "Not a file."}
    hashers = {name: hashlib.new(name) for name in ("md5", "sha1", "sha256")}
    size = os.path.getsize(path)
    start = time.time()
    try:
        with open(path, "rb") as handle:
            while True:
                chunk = handle.read(CHUNK)
                if not chunk:
                    break
                for hasher in hashers.values():
                    hasher.update(chunk)
    except Exception as exc:
        return {"error": str(exc)}
    return {
        "path": path,
        "size": size,
        "md5": hashers["md5"].hexdigest(),
        "sha1": hashers["sha1"].hexdigest(),
        "sha256": hashers["sha256"].hexdigest(),
        "seconds": round(time.time() - start, 3),
    }


def verify_file(path, expected):
    expected = (expected or "").strip().lower()
    result = hash_file(path)
    if "error" in result:
        return result
    match = None
    for algo in ("sha256", "sha1", "md5"):
        if expected and expected == result[algo]:
            match = algo.upper()
            break
    result["match"] = bool(match)
    result["matched_algo"] = match
    return result


def _read_baselines():
    try:
        with open(BASELINE_PATH, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except Exception:
        return {}


def save_baseline(path):
    result = hash_file(path)
    if "error" in result:
        return result
    data = _read_baselines()
    data[result["path"]] = {
        "sha256": result["sha256"],
        "size": result["size"],
        "saved": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    try:
        os.makedirs(PROFILE_DIR, exist_ok=True)
        with open(BASELINE_PATH, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
    except Exception as exc:
        return {"error": str(exc)}
    return {**result, "baseline": "saved"}


def check_baseline(path):
    result = hash_file(path)
    if "error" in result:
        return result
    data = _read_baselines()
    saved = data.get(result["path"])
    if not saved:
        return {**result, "baseline": "missing"}
    changed = saved["sha256"] != result["sha256"]
    return {**result, "baseline": "changed" if changed else "unchanged",
            "saved_hash": saved["sha256"], "saved_at": saved["saved"]}
