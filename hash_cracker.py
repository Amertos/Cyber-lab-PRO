"""Multi-algorithm hash cracker with wordlist support."""

import hashlib
import os
import time

ALGOS = {
    32: "md5",
    40: "sha1",
    56: "sha224",
    64: "sha256",
    96: "sha384",
    128: "sha512",
}

DEFAULT_WORDLIST = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "wordlists", "top-100.txt")


def detect_algo(target):
    target = target.strip()
    if target.startswith("$2"):
        return "bcrypt"
    algo = ALGOS.get(len(target))
    return algo


def load_wordlist(path=None):
    path = path or DEFAULT_WORDLIST
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as handle:
            return [line.strip() for line in handle if line.strip()]
    except Exception:
        return []


def crack_hash(target, words=None, algo="auto", progress=None):
    target = (target or "").strip().lower()
    if not target:
        return {"error": "Enter a hash."}

    if algo == "auto":
        algo = detect_algo(target)
    if algo == "bcrypt":
        return {"error": "Bcrypt is salted and slow on purpose. A dictionary attack is not realistic."}
    if algo not in hashlib.algorithms_available:
        return {"error": "Unsupported hash length. Use MD5, SHA-1, SHA-2 or paste a wordlist."}

    wordlist = words if isinstance(words, list) else load_wordlist(words)
    if not wordlist:
        return {"error": "Wordlist is empty or missing."}

    start = time.time()
    for index, word in enumerate(wordlist, 1):
        candidate = word.strip()
        if not candidate:
            continue
        digest = hashlib.new(algo, candidate.encode("utf-8")).hexdigest()
        if progress and index % 50 == 0:
            progress(index, len(wordlist))
        if digest == target:
            return {
                "found": True,
                "password": candidate,
                "algo": algo.upper(),
                "attempts": index,
                "elapsed": round(time.time() - start, 4),
                "wordlist_size": len(wordlist),
            }

    return {
        "found": False,
        "algo": algo.upper(),
        "attempts": len(wordlist),
        "elapsed": round(time.time() - start, 4),
        "wordlist_size": len(wordlist),
    }
