<p align="center">
  <img src="cybersec_lab_banner.png" alt="Cyber Lab PRO Banner" width="100%">
</p>

<h1 align="center">🛡️ Cyber Lab PRO</h1>
<p align="center">
  <strong><em>Advanced Cybersecurity Toolkit & Educational Dashboard</em></strong>
</p>

<p align="center">
  <a href="https://www.python.org/">
    <img src="https://img.shields.io/badge/python-3.8+-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python Version">
  </a>
  <a href="#">
    <img src="https://img.shields.io/badge/version-2.0.0-00b894?style=for-the-badge" alt="Version">
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/license-MIT-green?style=for-the-badge" alt="License">
  </a>
  <a href="#">
    <img src="https://img.shields.io/badge/build-passing-brightgreen?style=for-the-badge" alt="Build Status">
  </a>
  <a href="https://github.com/Amertos/Cyber-lab-PRO/stargazers">
    <img src="https://img.shields.io/github/stars/Amertos/Cyber-lab-PRO?style=for-the-badge&color=gold" alt="Stars">
  </a>
</p>

<p align="center">
  <i>"Understanding the attack is the first step to building the defense."</i>
</p>

<hr>

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Modules](#-modules)
- [Installation](#-installation)
- [Usage](#-usage)
- [Screenshots](#-screenshots)
- [Project Structure](#-project-structure)
- [Technologies Used](#-technologies-used)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [License](#-license)
- [Disclaimer](#-disclaimer)
- [Contact](#-contact)

<hr>

## 🌟 Overview

**Cyber Lab PRO** is a comprehensive, all-in-one cybersecurity education platform built with **Python** and **CustomTkinter**. It features 14 integrated security modules that demonstrate real-world vulnerabilities, attack vectors, and defense mechanisms — all accessible through a stunning, high-performance graphical interface.

Designed for **developers**, **students**, and **security enthusiasts**, this toolkit bridges the gap between theoretical cybersecurity concepts and hands-on practical experience.

<hr>

## ✨ Features

| Feature | Description |
| :------ | :---------- |
| 🎨 **Modern UI/UX** | Sleek dark-mode interface with a scrollable navigation sidebar and responsive layout |
| ⚡ **Real-time Control** | Customizable brute-force simulator with adjustable speed slider and custom wordlist support |
| 🌍 **Geographic Intelligence** | Track IP locations and ISP data instantly with interactive results |
| 🖼️ **Steganography Engine** | Hide and extract secret messages inside image pixels with LSB encoding |
| 🔒 **Privacy Protection** | Remove hidden GPS/device metadata from photos before sharing |
| 🧩 **Modular Architecture** | Each tool is independently developed and easily extensible |
| 📊 **Real-time Logging** | Live output console with color-coded results for all operations |

<hr>

## 🧩 Modules

All 14 modules are organized into logical categories for easy navigation and learning.

### 🔐 Cryptography
| Module | File | Description |
| :----- | :--- | :---------- |
| Password Strength Checker | `strength_checker.py` | Analyzes password strength with real-time entropy calculation and crack-time estimation |
| Hash Generator | `hash_generator.py` | Generate MD5, SHA-1, SHA-256, SHA-512, and bcrypt hashes from text input |
| MD5 Hash Cracker | `hash_cracker.py` | Dictionary-based MD5 hash cracking with rainbow table visualization |
| Base64/HEX Encoder | `encoder.py` | Encode and decode text between Base64 and Hexadecimal formats |

### 🌐 Network Security
| Module | File | Description |
| :----- | :--- | :---------- |
| Port Scanner | `port_scanner.py` | Multi-threaded TCP port scanner with service detection (SYN & Connect scans) |
| DNS Reconnaissance | `dns_recon.py` | DNS record enumeration including A, AAAA, MX, NS, TXT, and CNAME lookups |
| IP Intelligence | `ip_info.py` | Geolocation lookup with ISP detection, coordinates, and ASN mapping |
| HTTP Header Scan | `header_scan.py` | Analyze web server security headers for OWASP compliance |

### 🕵️ Data Security
| Module | File | Description |
| :----- | :--- | :---------- |
| LSB Steganography | `stego.py` | Hide and extract secret messages inside PNG/BMP images using LSB encoding |
| EXIF Metadata Extractor | `exif_tool.py` | Extract and remove EXIF metadata (GPS, device info) from image files |

### 🔨 Attack Simulations
| Module | File | Description |
| :----- | :--- | :---------- |
| Brute Force Simulator | `brute_demo.py` | Customizable brute-force attack with real-time speed control and wordlist support |
| Phishing Detector | `phishing_check.py` | Analyze URLs and emails for phishing indicators and risk scoring |
| Malware Keylogger Sandbox | `key_sandbox.py` | Simulated keylogger behavior analysis in a controlled sandbox environment |

### 🗑️ System Tools
| Module | File | Description |
| :----- | :--- | :---------- |
| Secure File Shredder | `shredder.py` | Multi-pass secure file deletion with DoD 5220.22-M compliant wiping |

<hr>

## 🚀 Installation

### Prerequisites
- **Python 3.8+** installed on your system
- **pip** package manager
- **Git** (for cloning)

### Step 1: Clone the Repository

```bash
git clone https://github.com/Amertos/Cyber-lab-PRO.git
cd Cyber-lab-PRO
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

> **Requirements:** `customtkinter`, `pillow`, `bcrypt`, `requests`

### Step 3: Launch the Application

```bash
python app.py
```

> On Windows, you can also use `py app.py`

<hr>

## 🎮 Usage

1. **Launch** the application using the command above.
2. **Navigate** through the sidebar to explore available tools.
3. **Select** a module to open its interface in the main panel.
4. **Follow** the on-screen instructions for each tool.
5. **Monitor** results in the real-time output console.

> 💡 **Pro Tip:** Start with the **Password Strength Checker** and **Hash Generator** to familiarize yourself with the interface before exploring advanced modules.

<hr>

## 📸 Screenshots

> *Launch the application to experience the full Cyber Dark-themed interface locally.*

| Dashboard | Network Tools | Cryptography |
| :-------: | :-----------: | :----------: |
| _(Coming soon)_ | _(Coming soon)_ | _(Coming soon)_ |

<hr>

## 📁 Project Structure

```
Cyber-lab-PRO/
├── app.py                     # Main application entry point
├── brute_demo.py              # Brute force simulator
├── dns_recon.py               # DNS reconnaissance tool
├── encoder.py                 # Base64/HEX encoder/decoder
├── exif_tool.py               # EXIF metadata extractor
├── hash_cracker.py            # MD5 hash cracker
├── hash_generator.py          # Hash generator
├── header_scan.py             # HTTP header security scanner
├── ip_info.py                 # IP intelligence & geolocation
├── key_sandbox.py             # Keylogger sandbox simulation
├── phishing_check.py          # Phishing URL/email detector
├── port_scanner.py            # TCP port scanner
├── shredder.py                # Secure file shredder
├── stego.py                   # LSB steganography tool
├── strength_checker.py        # Password strength analyzer
├── cybersec_lab_banner.png    # Application banner image
├── attacks.md                 # Documentation of attack vectors
├── requirements.txt           # Python dependencies
├── LICENSE                    # MIT License
└── README.md                  # Project documentation
```

<hr>

## 🛠️ Technologies Used

| Technology | Purpose |
| :--------- | :------ |
| [Python 3](https://www.python.org/) | Core programming language |
| [CustomTkinter](https://customtkinter.tomschimansky.com/) | Modern UI framework for desktop applications |
| [Pillow (PIL)](https://python-pillow.org/) | Image processing for steganography and EXIF handling |
| [bcrypt](https://pypi.org/project/bcrypt/) | Secure password hashing and verification |
| [Requests](https://requests.readthedocs.io/) | HTTP client for IP intelligence and header scanning |

<hr>

## 🗺️ Roadmap

- [x] Core application framework
