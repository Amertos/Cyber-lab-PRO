<p align="center">
  <img src="cybersec_lab_banner.png" alt="Cyber Lab PRO banner" width="100%">
</p>

<h1 align="center">🛡️ Cyber Lab PRO</h1>

<p align="center">
  <strong>29 security tools. One desktop lab. Zero telemetry. Real progress.</strong><br>
  <em>Learn how attacks work by running them safely. Learn how defences work by watching them stop the attack.</em>
</p>

<p align="center">
  <a href="https://www.python.org/">
    <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+">
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/license-MIT-00d68f?style=for-the-badge" alt="MIT License">
  </a>
  <img src="https://img.shields.io/badge/version-2.2.0-a78bfa?style=for-the-badge" alt="Version 2.2.0">
  <a href="https://github.com/Amertos/Cyber-lab-PRO/stargazers">
    <img src="https://img.shields.io/github/stars/Amertos/Cyber-lab-PRO?style=for-the-badge&color=f5a524" alt="Stars">
  </a>
  <img src="https://img.shields.io/badge/telemetry-none-ff5d5d?style=for-the-badge" alt="No telemetry">
</p>

<p align="center">
  <a href="#-whats-new-in-22">What's new</a> ·
  <a href="#-why-this-repo-is-different">Why it is different</a> ·
  <a href="#-the-29-modules">Modules</a> ·
  <a href="#-installation">Installation</a> ·
  <a href="#-how-a-session-feels">Demo</a> ·
  <a href="#-faq">FAQ</a>
</p>

---

## 🌍 What is Cyber Lab PRO?

Cyber Lab PRO is a desktop security workbench for **Python learners, students and junior defenders**. It puts 29 practical tools in one fast, dark interface. Practice becomes a game: every action gives XP, ranks and achievements, so people keep going instead of closing the app.

It is **not** a console for attacking other people's systems. Every offensive tool is a sandbox or a simulation. Every module ends with the defence that stops the attack.

> _"You cannot defend what you do not understand. So understand it — safely."_

---

## 🚀 What's new in 2.2

| Area | What changed |
| :--- | :----------- |
| **New: Authenticator (2FA)** | Generate six-digit TOTP codes locally from a Base32 secret or an `otpauth://` link. A live countdown shows when the code changes |
| **New: Hash Identifier** | Paste a hash and name the likely algorithm from its prefix and length, fully offline |
| **Smoother UI** | Pages slide in, the XP bar fills slowly, dashboard numbers count up, toasts glide in and the status dot pulses |
| **New achievements** | *Time Keeper* and *Fingerprinter* (now 16) |
| **Module count** | 27 → 29 |

The 2.1 release added breach check, email headers, IOC extraction, subdomain scanning, file inspection, the hardening checklist, sidebar search and report export. The 2.0 rebuild added the repaired startup, flat imports, thread-safe UI, XP profile and one-click audit.

---

## 🏆 Why this repo is different

Most "cyber toolkit" repositories are a folder of scripts with a screenshot. This one is a product.

### 🎯 Mission Mode
- **XP** for completed actions, **7 ranks** from *Rookie* to *Legend*
- **16 achievements**, from *First Contact* to *Sentinel*
- **Day streak** and a **daily mission** that changes with the date
- **Achievement toasts** that appear while you work
- Stored in one local JSON file. No account, no cloud

### 🏁 One-click Full Site Audit
Type a domain and get one grade from 0 to 100:

1. Six weighted security headers
2. TLS certificate, protocol and cipher
3. HTTP → HTTPS redirect
4. `/.well-known/security.txt`
5. Technology leaks in headers

Then **export the report** as Markdown or JSON and send it to a teammate.

### 🕵️ A breach check that respects privacy
The Breach Check module uses the k-anonymity range API. It hashes the password, sends **only the first 5 characters**, and matches the rest on your computer. The service never sees the password or the full hash.

### 🧬 A DNS client with no DNS library
`dns_recon.py` builds raw DNS packets over UDP and parses compressed names itself. Real A, AAAA, MX, NS, TXT and CNAME answers with one less dependency.

### 🧰 A defender's toolkit, not just attack demos
IOC extraction with defanged output, email header triage, file entropy inspection, brute-force detection in logs, and a hardening checklist. These are the tasks junior analysts do on day one.

### 🔒 Local-first by design
No sign-in, no analytics, no uploads. Network calls happen only when you start them, against the host you type.

---

## 🧩 The 29 modules

### 🔐 Cryptography
| # | Module | What it does |
| :- | :----- | :----------- |
| 1 | **Password Strength Lab** | Entropy, pattern checks, common-password blacklist and crack-time estimate |
| 2 | **Password Generator** | Strong passwords and passphrases via `secrets` |
| 3 | **Breach Check** | k-anonymity check against known breach data |
| 4 | **Hash Lab** | MD5, SHA-1, SHA-256, SHA-512 and bcrypt with a safety verdict |
| 5 | **Hash Identifier** | Names the likely algorithm from the hash prefix and length, offline |
| 6 | **Hash Cracker** | Dictionary attack with automatic algorithm detection |
| 7 | **Encoder Suite** | Base64, hex, URL, binary, ROT13, reverse and auto-decode |
| 8 | **JWT Inspector** | Decode tokens and flag `alg: none`, missing expiry, leaked claims |
| 9 | **Authenticator (2FA)** | Local TOTP codes from a secret or `otpauth://` link, with a countdown |

### 🌐 Network
| # | Module | What it does |
| :- | :----- | :----------- |
| 10 | **Port Scanner** | Threaded TCP scan of `top`, a list or a range, with banners |
| 11 | **DNS Recon** | Built-in UDP resolver for A, AAAA, MX, NS, TXT and CNAME |
| 12 | **Subdomain Scanner** | 90-name wordlist, threaded lookups, live host list |
| 13 | **IP Intelligence** | Country, city, ISP, ASN, coordinates and network type |
| 14 | **Security Headers** | Six weighted checks, cookie flags, leaks and a letter grade |
| 15 | **TLS Checker** | Subject, issuer, SANs, protocol, cipher and days to expiry |
| 16 | **Full Site Audit** | Everything combined into one score, grade and fix list. Export to MD or JSON |

### 🕵️ Threat intelligence
| # | Module | What it does |
| :- | :----- | :----------- |
| 17 | **Email Header Analyzer** | From/Reply-To/Return-Path mismatches, SPF/DKIM/DMARC, hop count |
| 18 | **IOC Extractor** | IPs, domains, URLs, emails, hashes and CVEs, defanged, with JSON/CSV export |
| 19 | **File Inspector** | Real type from magic bytes, entropy, strings and suspicious markers |

### 🔐 Data and privacy
| # | Module | What it does |
| :- | :----- | :----------- |
| 20 | **Steganography** | LSB hide and reveal in PNG/BMP with capacity checks |
| 21 | **EXIF Metadata** | Read GPS and device data, then strip it into a clean copy |
| 22 | **File Integrity** | MD5/SHA-1/SHA-256, verify a known hash, save and check a baseline |
| 23 | **File Shredder** | 1–7 overwrite passes, confirmation and a pass log |

### ⚔️ Attack lab (simulated and defensive)
| # | Module | What it does |
| :- | :----- | :----------- |
| 24 | **Brute Force Demo** | Offline wordlist simulation with delay and lockout |
| 25 | **Phishing Detector** | Keywords, URL tricks, typosquatting, punycode and defanged links |
| 26 | **Log Analyzer** | Failure bursts per IP and successful logins that follow them |
| 27 | **Keylogger Sandbox** | Safe keystroke demo and an honest explanation |

### 🎓 Academy
| # | Module | What it does |
| :- | :----- | :----------- |
| 28 | **Hardening Checklist** | 18 practical steps with saved progress and the *Sentinel* achievement |
| 29 | **Security Quiz** | 12 questions with explanations. Perfect score unlocks *Scholar* |

Plus the **Operations Dashboard** (stats, mission, achievements, system check, activity) and an **About** page.

---

## 🖥️ Architecture

```
┌───────────────────────────────────────────────────────────────┐
│                    app.py (CustomTkinter)                     │
│  header · searchable sidebar · dashboard · 31 pages · status  │
└──────────────┬─────────────────────────────┬──────────────────┘
               │                             │
       ┌───────▼────────┐           ┌────────▼─────────┐
       │  core_profile  │           │  feature modules │
       │  XP · ranks    │           │  breach · dns    │
       │  achievements  │           │  tls · audit     │
       │  checklist     │           │  ioc · email     │
       │  daily mission │           │  inspector · …   │
       └───────┬────────┘           └────────┬─────────┘
               │                             │
      ~/.cyber_lab_pro/           network only when you ask
      profile.json
      baselines.json
```

Scans run in worker threads. The UI reads a queue, so the window never freezes. The profile is written atomically.

---

## ⚡ Installation

**You need:** Python 3.10 or newer, `pip`, and `git`.

```bash
git clone https://github.com/Amertos/Cyber-lab-PRO.git
cd Cyber-lab-PRO
pip install -r requirements.txt
python app.py
```

On Windows use `py app.py`. On Linux the GUI may need `python3-tk`:

```bash
sudo apt install python3-tk
```

### Dependencies (four)
| Package | Used for |
| :------ | :------- |
| `customtkinter` | Desktop interface |
| `pillow` | Steganography and EXIF |
| `requests` | Headers, TLS redirect, IP lookup, breach check |
| `bcrypt` | Real password hashing in Hash Lab |

DNS, TLS, port scanning, JWT, logs, email headers, IOC extraction, subdomains, file inspection and the checklist use the **standard library only**.

---

## 🎮 How a session feels

1. **Open the app.** The dashboard shows rank, streak, mission and a system check.
2. **Press `Ctrl+F`.** Search "audit". The sidebar filters to the tool you need.
3. **Run a Full Site Audit** on your own site. Read the fix list. Export it.
4. **Test a password** you thought was strong. Check it against breaches.
5. **Paste a suspicious email header.** See the Reply-To mismatch.
6. **Drop a strange file into File Inspector.** See high entropy and shell strings.
7. **Finish the Hardening Checklist.** Earn *Sentinel* and a toast.
8. **Take the quiz** and come back tomorrow for the streak.

### Example audit report

```
Grade B · 78/100

[36/40] Security headers
    Header grade A. Missing: Permissions-Policy
[25/25] TLS certificate
    TLSv1.3 with TLS_AES_256_GCM_SHA384 (256 bit). Valid for 71 more days.
[15/15] HTTPS enforcement
    HTTP redirects to HTTPS (301).
[0/10]  security.txt
    No valid security.txt at /.well-known/security.txt.
[10/10] Information leaks
    No technology fingerprints in headers.
```

Real output depends on the site you test.

---

## 📁 Project layout

```
Cyber-lab-PRO/
├── app.py                     # Window, 31 pages, threading, search, toasts
├── core_profile.py            # XP, ranks, achievements, streak, checklist
├── strength_checker.py        # Entropy and crack time
├── password_generator.py      # secrets-based generator
├── breach_check.py            # k-anonymity breach lookup
├── hash_generator.py          # Multi-algorithm hashing
├── hash_id.py                 # Offline hash format identifier
├── totp_tool.py               # Local RFC 6238 two-factor codes
├── hash_cracker.py            # Dictionary attack
├── encoder.py                 # Base64 / hex / URL / binary / ROT13
├── jwt_inspector.py           # JWT decode and checks
├── port_scanner.py            # Threaded scanner
├── dns_recon.py               # Raw UDP DNS client
├── subdomain_enum.py          # Wordlist + threaded lookups
├── ip_info.py                 # IP geolocation
├── header_scan.py             # Header scoring
├── tls_checker.py             # Certificate inspection
├── site_audit.py              # One-click audit
├── email_header_analyzer.py   # SPF/DKIM/DMARC and sender checks
├── ioc_extractor.py           # Indicator extraction and export
├── file_inspector.py          # Magic bytes, entropy, strings
├── stego.py                   # LSB steganography
├── exif_tool.py               # EXIF read and strip
├── file_integrity.py          # Hashing and baselines
├── shredder.py                # Multi-pass deletion
├── brute_demo.py              # Safe brute-force simulation
├── phishing_check.py          # Phishing heuristics
├── log_analyzer.py            # Brute-force detection
├── key_sandbox.py             # Keylogger simulation
├── hardening.py               # Personal security checklist
├── cyber_quiz.py              # Academy questions
├── wordlists/
│   ├── top-100.txt            # Password demo list
│   └── subdomains.txt         # Subdomain wordlist
├── attacks.md                 # Attack theory and defences
├── requirements.txt
├── LICENSE
└── README.md
```

---

## ❓ FAQ

**Is this legal to use?**
The tools are legal. Using them on systems without permission is not. Scan your own machine, your own site, or a lab you were given.

**Does it send my data anywhere?**
No analytics or accounts. The breach check sends only 5 hash characters. IP intelligence contacts ip-api.com. Everything else stays local.

**Why does the hash cracker only try a wordlist?**
The lesson is salts and slow hashing, not a hot CPU. The bundled list keeps demos instant.

**Why did my hidden message disappear?**
You saved as JPEG. JPEG discards the bits that carry it. Use PNG or BMP.

**Can I add a module?**
Copy a module, return a dict or list, add a page method to `app.py`, and add one line to the sidebar list. That is it.

---

## 🗺️ Roadmap

- [x] Reliable startup and 29 tools
- [x] XP, ranks, 16 achievements, daily mission
- [x] One-click site audit with report export
- [x] Privacy-preserving breach check
- [x] Threat-intel tools and hardening checklist
- [x] Searchable sidebar and achievement toasts
- [x] Page transitions, animated XP bar, counting stats and pulsing status
- [x] Local 2FA codes and hash identification
- [ ] PDF report export
- [ ] Custom wordlists with progress bars
- [ ] Light theme and compact layout
- [ ] More quiz packs and guided labs

Open an issue with the module you want next.

---

## 🤝 Contributing

1. Fork the repo and create a branch.
2. Prefer the standard library where possible.
3. Test with `python app.py`.
4. Say what your change does and how you checked it.

Small, focused pull requests get merged fastest.

---

## 📜 License

MIT. See [LICENSE](LICENSE).

---

## ⚠️ Disclaimer

Cyber Lab PRO is for **education and authorised testing only**. You are responsible for how you use it. Never scan, probe or attack a system you do not own or have written permission to test. The attack modules are simulations and do not target real services.

---

## ⭐ If this helped you

Give the repo a star. It is the cheapest way to tell me the next module is worth building.

<p align="center">
  Built by <a href="https://github.com/Amertos">Amer Biberović (Amertos)</a><br>
  <sub>Understand the attack. Build the defence.</sub>
</p>
