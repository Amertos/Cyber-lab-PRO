"""One-click site audit: headers, TLS, HTTPS redirect and security.txt."""

import requests
from urllib.parse import urlparse

import header_scan
import tls_checker


def _host(domain):
    value = (domain or "").strip().lower()
    for prefix in ("https://", "http://"):
        if value.startswith(prefix):
            value = value[len(prefix):]
    return value.split("/")[0].split(":")[0]


def _check_redirect(host, timeout=8):
    try:
        response = requests.get(f"http://{host}", timeout=timeout, allow_redirects=False,
                                headers={"User-Agent": "CyberLabPRO/2.0"})
        location = response.headers.get("Location", "")
        if response.status_code in (301, 302, 307, 308) and location.startswith("https://"):
            return True, f"HTTP redirects to HTTPS ({response.status_code})."
        return False, f"HTTP does not redirect to HTTPS (status {response.status_code})."
    except Exception as exc:
        return False, f"Redirect check failed: {exc}"


def _check_security_txt(host, timeout=8):
    try:
        response = requests.get(f"https://{host}/.well-known/security.txt",
                                timeout=timeout, headers={"User-Agent": "CyberLabPRO/2.0"})
        if response.status_code == 200 and "contact" in response.text.lower():
            return 10, "security.txt found with a contact address."
        return 0, "No valid security.txt at /.well-known/security.txt."
    except Exception as exc:
        return 0, f"security.txt check failed: {exc}"


def audit_site(domain):
    host = _host(domain)
    if not host:
        return {"error": "Enter a domain name."}

    sections = []
    score = 0

    headers = header_scan.scan_headers(host)
    if "error" in headers:
        sections.append({"name": "Security headers", "points": 0, "max": 40,
                         "detail": headers["error"], "status": "fail"})
    else:
        points = round(headers["score"] * 0.4)
        score += points
        missing = [r["header"] for r in headers["results"] if r["status"] == "fail"]
        detail = f"Header grade {headers['grade']}. "
        detail += ("Missing: " + ", ".join(missing)) if missing else "All checked headers present."
        sections.append({"name": "Security headers", "points": points, "max": 40,
                         "detail": detail, "status": "pass" if points >= 32 else "warn"})

    tls = tls_checker.check_tls(host)
    if "error" in tls:
        sections.append({"name": "TLS certificate", "points": 0, "max": 25,
                         "detail": tls["error"], "status": "fail"})
    else:
        points = round(tls["score"] * 0.25)
        score += points
        detail = (f"{tls['version']} with {tls['cipher']} ({tls['bits']} bit). "
                  f"Certificate valid for {tls['days_left']} more days. Issuer: {tls['issuer']}.")
        sections.append({"name": "TLS certificate", "points": points, "max": 25,
                         "detail": detail, "status": "pass" if points >= 20 else "warn"})

    redirect_ok, redirect_detail = _check_redirect(host)
    redirect_points = 15 if redirect_ok else 0
    score += redirect_points
    sections.append({"name": "HTTPS enforcement", "points": redirect_points, "max": 15,
                     "detail": redirect_detail, "status": "pass" if redirect_ok else "fail"})

    sec_points, sec_detail = _check_security_txt(host)
    score += sec_points
    sections.append({"name": "security.txt", "points": sec_points, "max": 10,
                     "detail": sec_detail, "status": "pass" if sec_points else "warn"})

    leak_points = 10
    leak_detail = "No technology fingerprints in headers."
    if "error" not in headers and headers.get("leaks"):
        leak_points = 0
        leak_detail = "Header leaks: " + "; ".join(headers["leaks"])
    score += leak_points
    sections.append({"name": "Information leaks", "points": leak_points, "max": 10,
                     "detail": leak_detail, "status": "pass" if leak_points else "warn"})

    findings = []
    if "error" not in headers:
        for row in headers["results"]:
            if row["status"] != "pass":
                findings.append(f"Add or fix {row['header']}: {row['why']}")
        for cookie in headers.get("cookie_issues", []):
            findings.append(f"Cookie flags: {cookie}")
    if "error" not in tls and tls.get("issues"):
        findings.extend(tls["issues"])
    if not redirect_ok:
        findings.append("Redirect all HTTP traffic to HTTPS with a 301.")

    return {
        "domain": host,
        "score": score,
        "grade": header_scan.grade_for(score),
        "sections": sections,
        "findings": findings[:20],
    }
