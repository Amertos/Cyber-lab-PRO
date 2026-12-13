"""A short security awareness quiz for the Academy page."""

QUESTIONS = [
    {
        "q": "What stops SQL injection?",
        "options": ["Hiding error messages", "Parameterised queries", "Longer passwords", "A firewall only"],
        "answer": 1,
        "why": "Parameterised queries keep user input separate from SQL code.",
    },
    {
        "q": "Which password is strongest?",
        "options": ["P@ssw0rd!", "Summer2024", "copper-mango-lantern-reef-42", "qwerty12345"],
        "answer": 2,
        "why": "Length and randomness beat symbol swaps every time.",
    },
    {
        "q": "A message says 'Your account is suspended, verify now'. What is the first red flag?",
        "options": ["It uses HTTPS", "Urgency and a request to verify", "It has a logo", "It is short"],
        "answer": 1,
        "why": "Urgency pushes you to act before you check the sender.",
    },
    {
        "q": "What does MFA add?",
        "options": ["A longer password", "A second, different proof of identity", "Faster login", "A backup email"],
        "answer": 1,
        "why": "A stolen password alone is not enough with a second factor.",
    },
    {
        "q": "Why is MD5 bad for passwords?",
        "options": ["It is too slow", "It is too fast and unsalted", "It is encrypted", "It is too long"],
        "answer": 1,
        "why": "GPUs can test billions of fast MD5 guesses per second.",
    },
    {
        "q": "What is salting a hash?",
        "options": ["Encrypting it twice", "Adding random data per password", "Compressing it", "Deleting it"],
        "answer": 1,
        "why": "A unique salt stops precomputed rainbow table attacks.",
    },
    {
        "q": "A photo shares your home address. Which data causes it?",
        "options": ["EXIF GPS", "The file name", "The image size", "The colour depth"],
        "answer": 0,
        "why": "Cameras store GPS in EXIF. Strip it before sharing.",
    },
    {
        "q": "What does the LSB technique hide data in?",
        "options": ["File headers", "The least significant bits of pixels", "DNS queries", "TLS certificates"],
        "answer": 1,
        "why": "Changing the lowest pixel bit is usually invisible to the eye.",
    },
    {
        "q": "Which DNS record lists mail servers?",
        "options": ["A", "MX", "TXT", "CNAME"],
        "answer": 1,
        "why": "MX records point to the mail exchangers for a domain.",
    },
    {
        "q": "What is the 'alg: none' JWT problem?",
        "options": ["The token is too long", "The token has no signature and can be forged", "It uses TLS", "It expires too fast"],
        "answer": 1,
        "why": "If a server accepts 'none', anyone can write their own token.",
    },
    {
        "q": "Which is the principle of least privilege?",
        "options": ["Give every user admin rights", "Give only the access the task needs", "Never use passwords", "Turn off logging"],
        "answer": 1,
        "why": "Small permissions limit the damage of a stolen account.",
    },
    {
        "q": "Log shows 500 failed logins from one IP in a minute. What is it?",
        "options": ["A backup job", "A brute-force attempt", "A DNS update", "Normal traffic"],
        "answer": 1,
        "why": "Volume plus errors from one source is a classic signature.",
    },
]


def grade(score, total):
    if total == 0:
        return "F"
    ratio = score / total
    if ratio == 1:
        return "S"
    if ratio >= 0.8:
        return "A"
    if ratio >= 0.6:
        return "B"
    if ratio >= 0.4:
        return "C"
    return "F"
