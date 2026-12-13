"""
Cyber Lab PRO - local profile engine.

Stores XP, rank, achievements, day streak and recent activity in a small
JSON file under the user's home folder. Nothing is sent anywhere.
"""

import json
import os
from datetime import date, timedelta

PROFILE_DIR = os.path.join(os.path.expanduser("~"), ".cyber_lab_pro")
PROFILE_PATH = os.path.join(PROFILE_DIR, "profile.json")

TOTAL_MODULES = 29

RANKS = [
    (0, "Rookie"),
    (150, "Analyst"),
    (400, "Operator"),
    (800, "Specialist"),
    (1500, "Expert"),
    (2500, "Elite"),
    (4000, "Legend"),
]

ACHIEVEMENTS = {
    "first_contact": ("First Contact", "Use any module for the first time."),
    "scout": ("Recon Scout", "Use 5 different modules."),
    "cartographer": ("Cartographer", "Use 10 different modules."),
    "auditor": ("Auditor", "Run a full Site Audit."),
    "ghost": ("Ghost", "Hide a message inside an image."),
    "cracker": ("Cracker", "Recover a password from a hash."),
    "defender": ("Defender", "Spot a brute-force pattern in logs."),
    "keymaster": ("Key Master", "Generate a strong password or passphrase."),
    "scholar": ("Scholar", "Answer every quiz question correctly."),
    "consistent": ("Consistent", "Use the lab on 7 different days."),
    "veteran": ("Veteran", "Reach 1000 XP."),
    "legend": ("Legend", "Reach 4000 XP."),
    "researcher": ("Researcher", "Find a live subdomain."),
    "sentinel": ("Sentinel", "Complete the hardening checklist."),
    "timekeeper": ("Time Keeper", "Generate a 2FA code."),
    "fingerprinter": ("Fingerprinter", "Identify a hash format."),
}

MISSIONS = [
    "Run the Password Strength Checker on a password you use. Fix the weak parts.",
    "Hash a file with File Integrity and save a baseline.",
    "Run a full Site Audit on a site you own. Read the grade.",
    "Use the TLS Checker on a domain and check the days left on the certificate.",
    "Hide a short message in a PNG image with Steganography.",
    "Find the brute-force attack in a sample auth log with Log Analyzer.",
    "Decode a JWT token and check its expiry with JWT Inspector.",
    "Generate a 5-word passphrase and try to memorise it.",
    "Scan 127.0.0.1 with the Port Scanner. Note the open ports.",
    "Check a domain's DNS records with DNS Recon.",
    "Run the phishing detector on a message from your spam folder.",
    "Take the Academy quiz. Aim for a perfect score.",
]


def _blank():
    return {
        "xp": 0,
        "modules": [],
        "achievements": [],
        "days": [],
        "history": [],
        "checklist": [],
    }


def load():
    try:
        with open(PROFILE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        base = _blank()
        base.update({k: data.get(k, v) for k, v in base.items()})
        return base
    except Exception:
        return _blank()


def save(data):
    try:
        os.makedirs(PROFILE_DIR, exist_ok=True)
        tmp = PROFILE_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(tmp, PROFILE_PATH)
    except Exception:
        pass


def rank_for(xp):
    current = RANKS[0]
    for need, name in RANKS:
        if xp >= need:
            current = (need, name)
    return current


def next_rank(xp):
    for need, name in RANKS:
        if xp < need:
            return need, name
    return None


def _streak(days):
    if not days:
        return 0
    seen = set(days)
    cursor = date.today()
    if cursor.isoformat() not in seen:
        cursor = cursor - timedelta(days=1)
    count = 0
    while cursor.isoformat() in seen:
        count += 1
        cursor = cursor - timedelta(days=1)
    return count


def _check_achievements(p):
    have = set(p["achievements"])
    new = []

    def give(key, ok):
        if ok and key not in have:
            have.add(key)
            new.append(key)

    xp = p["xp"]
    mods = len(p["modules"])
    give("first_contact", mods >= 1)
    give("scout", mods >= 5)
    give("cartographer", mods >= 10)
    give("consistent", len(p["days"]) >= 7)
    give("veteran", xp >= 1000)
    give("legend", xp >= 4000)
    p["achievements"] = sorted(have)
    return new


def record(module, xp=25, summary=""):
    """Add a module use, XP and activity entry. Returns new achievements."""
    p = load()
    if module and module not in p["modules"]:
        p["modules"].append(module)
    p["xp"] = int(p.get("xp", 0)) + int(xp)
    today = date.today().isoformat()
    if today not in p["days"]:
        p["days"].append(today)
    p["history"].insert(0, {
        "date": today,
        "module": module,
        "summary": (summary or "")[:160],
    })
    p["history"] = p["history"][:60]
    unlocked = _check_achievements(p)
    save(p)
    return [ACHIEVEMENTS[k] for k in unlocked]


def award_achievement(key):
    p = load()
    if key not in p["achievements"]:
        p["achievements"].append(key)
        p["achievements"].sort()
        save(p)
        return ACHIEVEMENTS.get(key)
    return None


def toggle_checklist(key, done):
    p = load()
    items = set(p.get("checklist", []))
    if done:
        items.add(key)
    else:
        items.discard(key)
    p["checklist"] = sorted(items)
    save(p)
    return len(items)


def checklist_state():
    return set(load().get("checklist", []))


def daily_mission():
    return MISSIONS[date.today().toordinal() % len(MISSIONS)]


def summary():
    p = load()
    xp = p["xp"]
    need, name = rank_for(xp)
    nxt = next_rank(xp)
    try:
        import hardening
        checklist_total = hardening.total()
    except Exception:
        checklist_total = 0
    return {
        "xp": xp,
        "rank": name,
        "next_rank": nxt[1] if nxt else None,
        "next_xp": nxt[0] if nxt else xp,
        "rank_floor": need,
        "rank_ceil": nxt[0] if nxt else max(xp, 1),
        "modules_used": len(p["modules"]),
        "total_modules": TOTAL_MODULES,
        "achievements": [ACHIEVEMENTS[k] for k in p["achievements"] if k in ACHIEVEMENTS],
        "achievement_count": len(p["achievements"]),
        "total_achievements": len(ACHIEVEMENTS),
        "streak": _streak(p["days"]),
        "history": p["history"][:8],
        "days": len(p["days"]),
        "checklist_done": len(p.get("checklist", [])),
        "checklist_total": checklist_total,
    }
