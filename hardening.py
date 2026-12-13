"""A practical personal hardening checklist. Progress is saved locally."""

CHECKLIST = [
    ("Accounts & passwords", [
        ("passwords_manager", "Use a password manager",
         "One strong master phrase. Unique passwords for every account."),
        ("passwords_mfa", "Turn on multi-factor authentication",
         "Email, bank and work accounts first. Prefer an app or a key over SMS."),
        ("passwords_unique", "Stop reusing passwords",
         "Check your email in the Breach Check tool and change reused passwords."),
        ("passwords_recovery", "Set account recovery options",
         "A backup email and recovery codes in a safe place."),
    ]),
    ("Devices", [
        ("devices_updates", "Turn on automatic updates",
         "Operating system, browser and phone. Patch day is defence day."),
        ("devices_lock", "Use a screen lock and disk encryption",
         "BitLocker, FileVault or LUKS. A stolen laptop should be a brick."),
        ("devices_backup", "Keep a tested backup",
         "3 copies, 2 media, 1 off-site. Test a restore, not just the backup."),
        ("devices_admin", "Work as a normal user",
         "Use an admin account only when you must."),
    ]),
    ("Network", [
        ("network_router", "Update the router and change its password",
         "Default admin passwords are public knowledge."),
        ("network_wifi", "Use WPA2 or WPA3 and disable WPS",
         "WPS PINs fall in hours."),
        ("network_guest", "Put guests and smart devices on a guest network",
         "A hacked camera should not see your laptop."),
    ]),
    ("Browser", [
        ("browser_https", "Use HTTPS-only mode",
         "Available in Firefox, Edge, Chrome and Brave."),
        ("browser_extensions", "Review extensions",
         "Remove what you do not use. Extensions can read every page."),
        ("browser_blocker", "Use an ad and tracker blocker",
         "It also blocks many malicious ads."),
    ]),
    ("Developer & web owner", [
        ("dev_secrets", "Keep secrets out of git",
         "Use environment variables. Add .env to .gitignore. Rotate leaked keys."),
        ("dev_deps", "Update dependencies",
         "Run pip audit or npm audit. Pin and review new packages."),
        ("dev_headers", "Add security headers",
         "Run the Full Site Audit on your own site and fix the list."),
        ("dev_logs", "Read your auth logs",
         "The Log Analyzer shows brute-force bursts in seconds."),
    ]),
]


def all_items():
    for category, items in CHECKLIST:
        for key, title, how in items:
            yield category, key, title, how


def total():
    return sum(1 for _ in all_items())
