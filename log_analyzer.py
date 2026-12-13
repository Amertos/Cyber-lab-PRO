"""Defensive log analysis: find brute-force attempts in auth logs."""

import re
from collections import Counter

IP = r"(\d{1,3}(?:\.\d{1,3}){3})"

FAIL_PATTERNS = [
    re.compile(r"Failed password for (?:invalid user )?(\S+) from " + IP),
    re.compile(r"Failed login (?:attempt )?for (?:user )?(\S+).*?from " + IP, re.IGNORECASE),
    re.compile(r"authentication failure;.*?rhost=" + IP, re.IGNORECASE),
    re.compile(r"Invalid user (\S+) from " + IP),
    re.compile(r"Failed to authenticate.*?from " + IP, re.IGNORECASE),
]

SUCCESS_PATTERNS = [
    re.compile(r"Accepted (?:password|publickey) for (\S+) from " + IP),
    re.compile(r"Successful login for (?:user )?(\S+).*?from " + IP, re.IGNORECASE),
    re.compile(r"New session \d+ of user (\S+)", re.IGNORECASE),
]

THRESHOLD = 5  # failures from one IP before we flag it


def analyze_logs(text, threshold=THRESHOLD):
    text = text or ""
    lines = [line for line in text.splitlines() if line.strip()]
    top_level = []

    failures = Counter()
    users = Counter()
    successes = []
    events = []

    for index, line in enumerate(lines):
        matched = False
        for pattern in FAIL_PATTERNS:
            m = pattern.search(line)
            if m:
                groups = [g for g in m.groups() if g]
                ip = groups[-1] if groups else "unknown"
                user = groups[0] if len(groups) > 1 else "unknown"
                failures[ip] += 1
                users[user] += 1
                events.append({"index": index, "type": "fail", "ip": ip, "user": user})
                matched = True
                break
        if matched:
            continue
        for pattern in SUCCESS_PATTERNS:
            m = pattern.search(line)
            if m:
                groups = [g for g in m.groups() if g]
                ip = groups[-1] if groups and re.fullmatch(IP.strip("()"), groups[-1]) else "unknown"
                user = groups[0] if groups else "unknown"
                successes.append({"ip": ip, "user": user, "index": index})
                events.append({"index": index, "type": "success", "ip": ip, "user": user})
                break

    alerts = []
    for ip, count in failures.most_common():
        if count >= threshold:
            alerts.append(f"Possible brute force: {count} failed logins from {ip}.")
    for success in successes:
        earlier = [e for e in events if e["type"] == "fail" and e["ip"] == success["ip"]
                   and e["index"] < success["index"]]
        if len(earlier) >= threshold:
            alerts.append(
                f"{success['ip']} failed {len(earlier)} times and then logged in as "
                f"'{success['user']}'. Check for a breach."
            )
    if failures and not alerts:
        alerts.append("Failed logins found, but below the alert threshold.")

    timeline = []
    for ip, count in failures.most_common(8):
        bar = "#" * min(count, 30)
        timeline.append({"ip": ip, "count": count, "bar": bar})

    return {
        "total_lines": len(lines),
        "failed": sum(failures.values()),
        "success": len(successes),
        "top_ips": failures.most_common(10),
        "top_users": users.most_common(10),
        "alerts": alerts,
        "timeline": timeline,
        "threshold": threshold,
    }
