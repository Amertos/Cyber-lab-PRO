"""Subdomain discovery with a bundled wordlist and DNS lookups."""

import concurrent.futures
import os
import socket

WORDLIST = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "wordlists", "subdomains.txt")


def default_wordlist():
    return WORDLIST


def load_words(path=None):
    try:
        with open(path or WORDLIST, "r", encoding="utf-8", errors="ignore") as handle:
            return [line.strip().lower() for line in handle
                    if line.strip() and not line.startswith("#")]
    except Exception:
        return []


def _probe(host):
    try:
        _, _, addresses = socket.gethostbyname_ex(host)
        unique = sorted(set(addresses))
        if unique:
            return {"host": host, "ips": unique}
    except Exception:
        pass
    return None


def scan(domain, words=None, threads=40, log_callback=None):
    log = log_callback or (lambda message: None)
    domain = (domain or "").strip().lower()
    for prefix in ("https://", "http://"):
        if domain.startswith(prefix):
            domain = domain[len(prefix):]
    domain = domain.split("/")[0].strip(".")
    if not domain:
        return {"error": "Enter a domain name."}

    candidates = words if isinstance(words, list) else load_words(words)
    if not candidates:
        return {"error": "The subdomain wordlist is empty."}

    hosts = [f"{word}.{domain}" for word in candidates]
    log(f"[*] Checking {len(hosts)} names for {domain}...")

    found = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(threads, len(hosts))) as pool:
        futures = [pool.submit(_probe, host) for host in hosts]
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            if result:
                found.append(result)
                log(f"[+] {result['host']} -> {', '.join(result['ips'])}")

    found.sort(key=lambda row: row["host"])
    log(f"[*] Done. {len(found)} of {len(hosts)} names resolve.")
    return {"domain": domain, "found": found, "checked": len(hosts)}
