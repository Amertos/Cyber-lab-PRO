"""Email header analysis: sender mismatches and SPF/DKIM/DMARC results."""

import re
from email import policy
from email.parser import Parser
from email.utils import parseaddr


def _domain(value):
    _, address = parseaddr(value or "")
    if "@" not in address:
        return ""
    return address.split("@")[-1].lower().strip(">")


def analyze_headers(raw):
    raw = (raw or "").strip()
    if not raw:
        return {"error": "Paste the full email headers first."}

    try:
        message = Parser(policy=policy.default).parsestr(raw)
    except Exception as exc:
        return {"error": f"Cannot parse headers: {exc}"}

    fields = ["From", "Reply-To", "Return-Path", "Subject", "Date",
              "Message-ID", "Authentication-Results", "Received-SPF",
              "DKIM-Signature", "X-Mailer"]
    headers = {name: str(message.get(name, "") or "") for name in fields}
    received = message.get_all("Received", []) or []

    from_domain = _domain(headers["From"])
    reply_domain = _domain(headers["Reply-To"])
    return_domain = _domain(headers["Return-Path"])

    findings = []
    if reply_domain and from_domain and reply_domain != from_domain:
        findings.append(f"Reply-To domain ({reply_domain}) differs from From ({from_domain}).")
    if return_domain and from_domain and return_domain != from_domain:
        findings.append(f"Return-Path domain ({return_domain}) differs from From ({from_domain}).")
    if not headers["Message-ID"]:
        findings.append("No Message-ID. Legitimate mail servers normally add one.")

    auth_text = (headers["Authentication-Results"] + " " + headers["Received-SPF"]).lower()
    auth = {}
    for mechanism in ("spf", "dkim", "dmarc"):
        match = re.search(mechanism + r"=(\w+)", auth_text)
        value = match.group(1) if match else "missing"
        auth[mechanism] = value
        if value in ("fail", "softfail", "none", "missing"):
            findings.append(f"{mechanism.upper()} result: {value}.")

    if "dkim-signature" not in {k.lower() for k in message.keys()}:
        findings.append("No DKIM signature header found.")

    subject = headers["Subject"].lower()
    if any(word in subject for word in ("urgent", "verify", "suspended", "invoice", "payment failed")):
        findings.append("Subject uses urgency or payment wording.")

    if len(received) == 0:
        findings.append("No Received headers. The mail may not have travelled through a real server.")

    if not findings:
        findings.append("No obvious header problems found.")

    score = min(100, len(findings) * 15)
    return {
        "headers": headers,
        "auth": auth,
        "hops": len(received),
        "from_domain": from_domain,
        "findings": findings,
        "score": score,
        "risk": "HIGH" if score >= 60 else ("MEDIUM" if score >= 30 else "LOW"),
    }
