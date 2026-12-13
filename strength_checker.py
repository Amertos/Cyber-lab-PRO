"""Password strength analysis with entropy and crack-time estimation."""

import argparse
import math
import re

COMMON_PASSWORDS = {
    "123456", "password", "12345678", "qwerty", "123456789", "12345",
    "1234", "111111", "1234567", "dragon", "123123", "baseball",
    "abc123", "football", "monkey", "letmein", "shadow", "master",
    "666666", "qwertyuiop", "123321", "mustang", "1234567890",
    "michael", "654321", "superman", "1qaz2wsx", "7777777", "121212",
    "000000", "qazwsx", "123qwe", "killer", "trustno1", "jordan",
    "jennifer", "zxcvbnm", "asdfgh", "hunter", "buster", "soccer",
    "harley", "batman", "andrew", "tigger", "sunshine", "iloveyou",
    "charlie", "robert", "thomas", "hockey", "ranger", "daniel",
    "starwars", "klaster", "112233", "george", "computer", "michelle",
    "jessica", "pepper", "1111", "zxcvbn", "555555", "11111111",
    "131313", "freedom", "777777", "pass", "maggie", "159753",
    "aaaaaa", "ginger", "princess", "joshua", "cheese", "amanda",
    "summer", "love", "ashley", "nicole", "chelsea", "biteme",
    "matthew", "access", "yankees", "987654321", "dallas", "austin",
    "thunder", "taylor", "matrix", "admin", "secret", "welcome",
    "secret123", "admin123", "root", "toor", "passw0rd", "password1",
}

SEQUENCES = ("abcdefghijklmnopqrstuvwxyz", "0123456789", "qwertyuiop", "asdfghjkl")


def _charset_size(password):
    size = 0
    if re.search(r"[a-z]", password):
        size += 26
    if re.search(r"[A-Z]", password):
        size += 26
    if re.search(r"[0-9]", password):
        size += 10
    if re.search(r"[^a-zA-Z0-9]", password):
        size += 32
    return size


def calculate_entropy(password):
    size = _charset_size(password)
    if size == 0:
        return 0.0
    return len(password) * math.log2(size)


def human_time(seconds):
    if seconds < 1:
        return "less than a second"
    units = [
        (60, "seconds", 1),
        (3600, "minutes", 60),
        (86400, "hours", 3600),
        (31_536_000, "days", 86400),
        (31_536_000 * 1000, "years", 31_536_000),
    ]
    if seconds < 60:
        return f"{seconds:.0f} seconds"
    if seconds < 3600:
        return f"{seconds / 60:.0f} minutes"
    if seconds < 86400:
        return f"{seconds / 3600:.0f} hours"
    if seconds < 31_536_000:
        return f"{seconds / 86400:.0f} days"
    if seconds < 31_536_000 * 1000:
        return f"{seconds / 31_536_000:.0f} years"
    return "more than a billion years"


def crack_time(entropy_bits, guesses_per_second=1e10):
    """Average time to brute force, at 10 billion guesses per second."""
    if entropy_bits <= 0:
        return "instantly"
    guesses = (2 ** min(entropy_bits, 200)) / 2
    return human_time(guesses / guesses_per_second)


def analyze_strength(password):
    length = len(password)
    has_upper = bool(re.search(r"[A-Z]", password))
    has_lower = bool(re.search(r"[a-z]", password))
    has_digit = bool(re.search(r"[0-9]", password))
    has_special = bool(re.search(r"[^a-zA-Z0-9]", password))
    entropy = calculate_entropy(password)
    lower = password.lower()
    warnings = []
    checks = [
        ("At least 12 characters", length >= 12),
        ("Uppercase letter", has_upper),
        ("Lowercase letter", has_lower),
        ("Number", has_digit),
        ("Special character", has_special),
    ]

    score = min(100, int(entropy * 1.6))
    if length < 8:
        warnings.append("Shorter than 8 characters.")
    if lower in COMMON_PASSWORDS:
        score = min(score, 10)
        warnings.append("This is one of the most common passwords.")
    if re.fullmatch(r"(.)\1+", password):
        score = min(score, 15)
        warnings.append("One character repeated many times.")
    for seq in SEQUENCES:
        if password and password.lower() in seq:
            score = min(score, 20)
            warnings.append("This is a keyboard or alphabet sequence.")
            break
    if re.search(r"(19|20)\d{2}", password):
        warnings.append("Contains a year. Attackers try these first.")

    if score < 40:
        grade, advice = "WEAK", "Use a long passphrase of 4 or more random words."
    elif score < 70:
        grade, advice = "MEDIUM", "Add length. Length beats symbols."
    else:
        grade, advice = "STRONG", "Good. Keep it unique to this account."

    return {
        "length": length,
        "has_upper": has_upper,
        "has_lower": has_lower,
        "has_digit": has_digit,
        "has_special": has_special,
        "entropy": entropy,
        "score": score,
        "grade": grade,
        "advice": advice,
        "checks": checks,
        "warnings": warnings,
        "crack_time": crack_time(entropy),
    }


def check_strength(password):
    r = analyze_strength(password)
    print(f"\n[*] Password length: {r['length']}")
    print(f"[*] Entropy: {r['entropy']:.2f} bits")
    print(f"[*] Score: {r['score']}/100")
    print(f"[*] Crack time (10 GH/s): {r['crack_time']}")
    print(f"[RESULT] {r['grade']} - {r['advice']}")
    for w in r["warnings"]:
        print(f"[!] {w}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Password strength checker")
    parser.add_argument("password", help="The password to analyze")
    args = parser.parse_args()
    check_strength(args.password)
