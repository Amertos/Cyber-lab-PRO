"""Extract indicators of compromise from pasted text."""

import ipaddress
import json
import re

URL_RE = re.compile(r"https?://[^\s<>\"')\]]+", re.IGNORECASE)
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
IPV4_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
HASH_RE = re.compile(r"\b[a-fA-F0-9]{32,64}\b")
CVE_RE = re.compile(r"\bCVE-\d{4}-\d{4,7}\b", re.IGNORECASE)

TLDS = ("com|net|org|io|co|dev|app|xyz|info|biz|ru|cn|de|uk|rs|hr|ba|eu|"
        "online|site|shop|me|ly|to|tk|top|link|click|zip|mov")
DOMAIN_RE = re.compile(
    r"\b(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+(?:" + TLDS + r")\b",
    re.IGNORECASE,
)


def defang(value):
    value = re.sub(r"^https?://", "hxxp://", value, flags=re.IGNORECASE)
    return value.replace(".", "[.]").replace("://", "[://]")


def _valid_ip(value):
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return False


def extract(text):
    text = text or ""
    urls = sorted(set(URL_RE.findall(text)))
    emails = sorted(set(EMAIL_RE.findall(text)))
    ips = sorted({ip for ip in IPV4_RE.findall(text) if _valid_ip(ip)})
    hashes = sorted({h.lower() for h in HASH_RE.findall(text)})
    cves = sorted({cve.upper() for cve in CVE_RE.findall(text)})

    domains = set()
    for url in urls:
        host = re.sub(r"^https?://", "", url, flags=re.IGNORECASE).split("/")[0].split(":")[0]
        if "." in host:
            domains.add(host.lower())
    for email in emails:
        domains.add(email.split("@")[-1].lower())
    for value in DOMAIN_RE.findall(text):
        if "@" not in value:
            domains.add(value.lower())

    private = [ip for ip in ips if ipaddress.ip_address(ip).is_private]

    return {
        "urls": urls,
        "domains": sorted(domains),
        "ips": ips,
        "private_ips": private,
        "emails": emails,
        "hashes": hashes,
        "cves": cves,
        "counts": {
            "urls": len(urls), "domains": len(domains), "ips": len(ips),
            "emails": len(emails), "hashes": len(hashes), "cves": len(cves),
        },
        "defanged": {
            "urls": [defang(u) for u in urls],
            "domains": [defang(d) for d in domains],
            "emails": [defang(e) for e in emails],
        },
    }


def to_json(data):
    return json.dumps(data, indent=2)


def to_csv(data):
    rows = ["type,value"]
    for kind in ("urls", "domains", "ips", "emails", "hashes", "cves"):
        for value in data[kind]:
            rows.append(f'{kind[:-1] if kind.endswith("s") else kind},"{value}"')
    return "\n".join(rows)
