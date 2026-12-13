"""Hash generator for MD5, SHA-1, SHA-256, SHA-512 and bcrypt."""

import argparse
import hashlib

try:
    import bcrypt
    HAS_BCRYPT = True
except ImportError:
    HAS_BCRYPT = False


def get_hashes(text):
    data = text.encode("utf-8")
    results = [
        {"algo": "MD5", "hash": hashlib.md5(data).hexdigest(),
         "status": "INSECURE - collision attacks are practical"},
        {"algo": "SHA-1", "hash": hashlib.sha1(data).hexdigest(),
         "status": "DEPRECATED - broken collisions"},
        {"algo": "SHA-256", "hash": hashlib.sha256(data).hexdigest(),
         "status": "GOOD for file integrity, not for passwords"},
        {"algo": "SHA-512", "hash": hashlib.sha512(data).hexdigest(),
         "status": "GOOD for integrity, too fast for passwords"},
    ]
    if HAS_BCRYPT:
        hashed = bcrypt.hashpw(data, bcrypt.gensalt(rounds=12))
        results.append({"algo": "Bcrypt", "hash": hashed.decode("utf-8"),
                        "status": "BEST PRACTICE - salted and deliberately slow"})
    else:
        results.append({"algo": "Bcrypt", "hash": "N/A",
                        "status": "SKIPPED - install the 'bcrypt' package"})
    return results


def generate_hashes(text):
    for row in get_hashes(text):
        print(f"{row['algo']}: {row['hash']}\n  {row['status']}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Hash generator")
    parser.add_argument("text")
    args = parser.parse_args()
    generate_hashes(args.text)
