"""Phishing indicator scanner for messages and URLs."""

import argparse
import re
from urllib.parse import urlparse

SUSPICIOUS_KEYWORDS = {
    "urgent": 12, "verify your account": 20, "verify": 8, "account suspended": 25,
    "act now": 15, "immediately": 10, "click here": 10, "confirm your": 15,
    "password": 6, "bank": 6, "credit card": 15, "social security": 25,
    "ssn": 25, "winner": 15, "prize": 12, "lottery": 20, "gift card": 20,
    "crypto": 8, "bitcoin": 8, "invoice": 8, "payment failed": 15,
    "unusual activity": 18, "limited time": 10, "final notice": 15,
    "dear customer": 12, "dear user": 12, "dear sir/madam": 12,
    "do not reply": 5, "unsubscribe": 3,
}

SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly",
    "rebrand.ly", "cutt.ly", "shorturl.at", "rb.gy",
}

SUSPICIOUS_TLDS = {
    ".zip", ".mov", ".tk", ".ml", ".ga", ".cf", ".gq", ".top", ".xyz",
    ".click", ".link", ".loan", ".work", ".support", ".rest", ".fit",
}

POPULAR_DOMAINS = [
    "google.com", "facebook.com", "instagram.com", "microsoft.com",
    "apple.com", "amazon.com", "netflix.com", "paypal.com", "github.com",
    "linkedin.com", "whatsapp.com", "outlook.com", "dropbox.com",
    "steampowered.com", "binance.com", "coinbase.com",
]

URL_RE = re.compile(r"(https?://[^\s<>\"')]+|www\.[^\s<>\"')]+)", re.IGNORECASE)


def levenshtein(a, b):
    if abs(len(a) - len(b)) > 2:
        return 3
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def defang(text):
    text = re.sub(r"^https?://", "hxxp://", text, flags=re.IGNORECASE)
    text = text.replace("://", "[://]").replace(".", "[.]").replace("@", "[@]")
    return text


def analyze_url(url):
    findings = []
    score = 0
    if not url.startswith(("http://", "https://")):
        url = "http://" + url
    try:
        parsed = urlparse(url)
    except Exception:
        return 20, ["Unparseable URL"]
    host = (parsed.hostname or "").lower()

    if parsed.scheme == "http":
        score += 10
        findings.append("Uses plain HTTP (+10)")
    if re.fullmatch(r"(\d{1,3}\.){3}\d{1,3}", host):
        score += 30
        findings.append("Raw IP address as host (+30)")
    if host.count(".") >= 4:
        score += 12
        findings.append("Very deep subdomain chain (+12)")
    if "xn--" in host:
        score += 25
        findings.append("Punycode domain, possible homograph attack (+25)")
    if "@" in url.split("//", 1)[-1]:
        score += 25
        findings.append("'@' in URL hides the real host (+25)")
    if host in SHORTENERS:
        score += 20
        findings.append("URL shortener hides the destination (+20)")
    for tld in SUSPICIOUS_TLDS:
        if host.endswith(tld):
            score += 12
            findings.append(f"High-abuse TLD '{tld}' (+12)")
            break
    if parsed.port and parsed.port not in (80, 443):
        score += 8
        findings.append(f"Unusual port {parsed.port} (+8)")
    if len(url) > 90:
        score += 8
        findings.append("Very long URL (+8)")
    if re.search(r"(login|signin|verify|secure|update|account)[.-]", host):
        score += 10
        findings.append("Credential bait words in host (+10)")

    for brand in POPULAR_DOMAINS:
        name, tld = brand.split(".", 1)
        if host == brand:
            break
        if name in host and not host.endswith("." + brand):
            score += 20
            findings.append(f"Brand name '{name}' on a different domain (+20)")
            break
        if tld in (".com", ".net") and levenshtein(host.split(".")[0], name) == 1:
            score += 25
            findings.append(f"Look-alike of {brand} (+25)")
            break
    return score, findings


def get_phishing_score(text):
    text = text or ""
    score = 0
    findings = []
    lower = text.lower()

    for word, points in SUSPICIOUS_KEYWORDS.items():
        if word in lower:
            score += points
            findings.append(f"Keyword '{word}' (+{points})")

    urls = URL_RE.findall(text)
    for url in urls:
        url_score, url_findings = analyze_url(url)
        score += url_score
        findings.extend(f"{f} in {url[:60]}" for f in url_findings)

    if re.search(r"\b(19|20)\d{2}\b.*\b(prize|winner|claim)\b", lower):
        score += 10
        findings.append("Old date near a prize offer (+10)")
    if re.search(r"http://", lower) and re.search(r"password|login|bank", lower):
        score += 15
        findings.append("Login request over plain HTTP (+15)")
    if text.count("!") >= 4:
        score += 5
        findings.append("Too many exclamation marks (+5)")
    if re.search(r"grandson|granddaughter|inheritance|beneficiary", lower):
        score += 20
        findings.append("Advance-fee / inheritance scam wording (+20)")

    if score >= 50:
        risk = "HIGH"
    elif score >= 25:
        risk = "MEDIUM"
    else:
        risk = "LOW"

    return {
        "score": score,
        "findings": findings,
        "risk_level": risk,
        "urls": [{"url": u, "defanged": defang(u)} for u in urls[:10]],
    }


def analyze_text(text):
    result = get_phishing_score(text)
    for item in result["findings"]:
        print(f"[-] {item}")
    print(f"\nScore: {result['score']}  Risk: {result['risk_level']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Phishing text and URL scanner")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-t", "--text")
    group.add_argument("-f", "--file")
    args = parser.parse_args()
    content = args.text if args.text else open(args.file, encoding="utf-8").read()
    analyze_text(content)
