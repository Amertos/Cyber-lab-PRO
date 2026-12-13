"""Password and passphrase generator built on the secrets module."""

import secrets
import string

WORDS = [
    "amber", "anchor", "atlas", "aurora", "bastion", "beacon", "birch",
    "bison", "blaze", "bramble", "breeze", "bronze", "canyon", "cedar",
    "cipher", "cobalt", "comet", "copper", "coral", "cosmos", "crimson",
    "crystal", "cypress", "dawn", "delta", "drift", "eagle", "ember",
    "falcon", "fern", "flint", "forest", "frost", "galaxy", "garnet",
    "glacier", "granite", "harbor", "hazel", "hollow", "indigo", "iris",
    "ivory", "jade", "jasper", "juniper", "kestrel", "lagoon", "lantern",
    "lunar", "maple", "marble", "meadow", "meteor", "mist", "monsoon",
    "nebula", "nickel", "north", "oak", "obsidian", "ocean", "onyx",
    "orbit", "orchid", "pebble", "pine", "plasma", "prairie", "prism",
    "quartz", "quill", "raven", "reef", "ridge", "river", "rook",
    "saffron", "sage", "sapphire", "shadow", "silver", "solar", "spruce",
    "stellar", "storm", "summit", "tundra", "turtle", "umber", "valley",
    "velvet", "vertex", "violet", "walnut", "willow", "winter", "wolf",
    "zenith", "zephyr",
]

AMBIGUOUS = "Il1O0"


def generate_password(length=16, symbols=True, numbers=True):
    length = max(8, min(int(length), 128))
    alphabet = string.ascii_letters
    if numbers:
        alphabet += string.digits
    if symbols:
        alphabet += "!@#$%^&*()-_=+[]{};:,.?"
    alphabet = "".join(c for c in alphabet if c not in AMBIGUOUS)
    # Guarantee at least one character from each chosen class.
    required = [secrets.choice(string.ascii_lowercase),
                secrets.choice(string.ascii_uppercase)]
    if numbers:
        required.append(secrets.choice(string.digits))
    if symbols:
        required.append(secrets.choice("!@#$%^&*()-_=+"))
    body = [secrets.choice(alphabet) for _ in range(max(0, length - len(required)))]
    chars = required + body
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)


def generate_passphrase(words=5, separator="-", capitalize=True, digits=True):
    words = max(3, min(int(words), 12))
    picked = [secrets.choice(WORDS) for _ in range(words)]
    if capitalize:
        picked = [w.capitalize() for w in picked]
    phrase = separator.join(picked)
    if digits:
        phrase += separator + str(secrets.randbelow(90) + 10)
    return phrase


def strength_hint(value):
    import strength_checker
    return strength_checker.analyze_strength(value)
