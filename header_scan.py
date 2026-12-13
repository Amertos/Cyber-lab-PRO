"""HTTP security header analysis with a weighted score and grade."""

import requests

CHECKS = [
    ("Strict-Transport-Security", 20, "Force HTTPS for all future visits."),
    ("Content-Security-Policy", 20, "Limit which scripts and resources may load."),
    ("X-Frame-Options", 10, "Stop clickjacking in iframes."),
    ("X-Content-Type-Options", 10, "Stop MIME sniffing. Value must be 'nosniff'."),
    ("Referrer-Policy", 10, "Control what the Referer header leaks."),
    ("Permissions-Policy", 10, "Disable browser features the site does not need."),
]

LEAKY_HEADERS = ["Server", "X-Powered-By", "X-AspNet-Version", "X-Generator"]


def grade_for(score):
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= 60:
        return "C"
    if score >= 40:
        return "D"
    return "F"


def scan_headers(url, timeout=8):
    raw_url = (url or "").strip()
    if not raw_url:
        return {"error": "Enter a URL or domain."}
    if not raw_url.startswith(("http://", "https://")):
        raw_url = "https://" + raw_url

    try:
        response = requests.get(raw_url, timeout=timeout, allow_redirects=True,
                                headers={"User-Agent": "CyberLabPRO/2.0"})
    except Exception as exc:
        return {"error": f"Request failed: {exc}"}

    headers = response.headers
    results = []
    for name, points, why in CHECKS:
        value = headers.get(name)
        status = "pass" if value else "fail"
        if name == "X-Content-Type-Options" and value and "nosniff" not in value.lower():
            status = "warn"
        results.append({
            "header": name,
            "value": value or "missing",
            "status": status,
            "points": points if status == "pass" else (points // 2 if status == "warn" else 0),
            "why": why,
        })

    score = sum(r["points"] for r in results)
    grade = grade_for(score)

    leaks = []
    for name in LEAKY_HEADERS:
        if headers.get(name):
            leaks.append(f"{name}: {headers[name]}")

    cookies = []
    for cookie in response.cookies:
        flags = []
        if not cookie.secure:
            flags.append("no Secure")
        if "httponly" not in str(cookie._rest).lower():
            flags.append("no HttpOnly")
        if flags:
            cookies.append(f"{cookie.name}: " + ", ".join(flags))

    return {
        "url": response.url,
        "status": response.status_code,
        "https": response.url.startswith("https://"),
        "score": score,
        "grade": grade,
        "results": results,
        "leaks": leaks,
        "cookie_issues": cookies,
    }
