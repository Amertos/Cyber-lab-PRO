"""Cyber Lab PRO 2.0 - main application window."""

import json
import os
import platform
import queue
import sys
import threading
import tkinter.filedialog as filedialog

import customtkinter as ctk

import breach_check
import brute_demo
import core_profile as profile
import cyber_quiz
import dns_recon
import email_header_analyzer
import encoder
import exif_tool
import file_inspector
import file_integrity
import hardening
import hash_cracker
import hash_generator
import hash_id
import header_scan
import ioc_extractor
import ip_info
import jwt_inspector
import key_sandbox
import log_analyzer
import password_generator
import phishing_check
import port_scanner
import shredder
import site_audit
import stego
import strength_checker
import subdomain_enum
import tls_checker
import totp_tool

FONT = "Segoe UI"
MONO = "Consolas"

BG = "#080c12"
PANEL = "#0d141d"
CARD = "#121a24"
BORDER = "#1e2a38"
TEXT = "#e6edf3"
MUTED = "#8b98a5"
ACCENT = "#00d68f"
BLUE = "#4a9eff"
WARN = "#f5a524"
DANGER = "#ff5d5d"
PURPLE = "#a78bfa"

VERSION = "2.2.0"

SAMPLE_EMAIL = """From: "PayPal Security" <service@paypa1-secure.tk>
Reply-To: recovery@mail-relay.example
Return-Path: <bounce@paypa1-secure.tk>
Subject: URGENT: verify your account now
Date: Mon, 12 Jan 2026 09:10:00 +0000
Message-ID: <abc123@mail-relay.example>
Authentication-Results: mx.example.net; spf=softfail smtp.mailfrom=paypa1-secure.tk; dmarc=none
"""

SAMPLE_IOC = """Firewall alert 2026-01-12:
Source 203.0.113.7 requested https://update-check.example.com/payload.zip
C2 domain: bad-actor.top and mail admin@paypa1-secure.tk
SHA-256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
Also seen: 198.51.100.23, 10.0.0.5 and CVE-2024-12345
"""

SAMPLE_LOG = """Jan 12 09:10:01 server sshd[100]: Failed password for invalid user admin from 203.0.113.7 port 51422 ssh2
Jan 12 09:10:02 server sshd[101]: Failed password for root from 203.0.113.7 port 51430 ssh2
Jan 12 09:10:03 server sshd[102]: Failed password for admin from 203.0.113.7 port 51444 ssh2
Jan 12 09:10:04 server sshd[103]: Failed password for oracle from 203.0.113.7 port 51452 ssh2
Jan 12 09:10:05 server sshd[104]: Failed password for test from 203.0.113.7 port 51460 ssh2
Jan 12 09:10:06 server sshd[105]: Failed password for admin from 203.0.113.7 port 51468 ssh2
Jan 12 09:10:09 server sshd[106]: Accepted password for admin from 203.0.113.7 port 51480 ssh2
Jan 12 09:31:12 server sshd[140]: Failed password for invalid user admin from 198.51.100.23 port 40122 ssh2
Jan 12 09:41:00 server sshd[160]: Accepted password for deploy from 192.0.2.44 port 40130 ssh2
"""


def _read_file_dialog():
    return filedialog.askopenfilename(title="Choose a file")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Cyber Lab PRO 2.2")
        self.geometry("1280x840")
        self.minsize(1080, 700)
        self.configure(fg_color=BG)
        self.current = None
        self.nav_buttons = {}

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_header()
        self._build_sidebar()
        self._build_status()

        self.content = ctk.CTkFrame(self, corner_radius=0, fg_color=BG)
        self.content.grid(row=1, column=1, sticky="nsew")

        self.show("home")
        self.after(900, self._pulse)

    # ------------------------------------------------------------------ layout
    def _build_header(self):
        head = ctk.CTkFrame(self, height=62, corner_radius=0, fg_color=PANEL)
        head.grid(row=0, column=0, columnspan=2, sticky="ew")
        head.grid_propagate(False)

        left = ctk.CTkFrame(head, fg_color="transparent")
        left.pack(side="left", padx=18)
        ctk.CTkLabel(left, text="🛡", font=(FONT, 22), text_color=ACCENT).pack(side="left")
        ctk.CTkLabel(left, text="CYBER LAB", font=(FONT, 19, "bold"),
                     text_color=TEXT).pack(side="left", padx=(8, 0))
        ctk.CTkLabel(left, text="PRO", font=(FONT, 19, "bold"),
                     text_color=ACCENT).pack(side="left", padx=(5, 0))

        right = ctk.CTkFrame(head, fg_color="transparent")
        right.pack(side="right", padx=18)
        self.rank_label = ctk.CTkLabel(right, text="Rookie · 0 XP", font=(FONT, 11), text_color=MUTED)
        self.rank_label.pack(side="right")
        self.xp_bar = ctk.CTkProgressBar(right, width=170, height=8, progress_color=ACCENT,
                                         fg_color="#1b2735")
        self.xp_bar.pack(side="right", padx=(0, 10), pady=8)
        self.xp_bar.set(0)
        self._xp_shown = 0.0

    def _build_sidebar(self):
        side = ctk.CTkFrame(self, width=236, corner_radius=0, fg_color=PANEL)
        side.grid(row=1, column=0, sticky="nsew")
        side.grid_propagate(False)

        self.search_entry = ctk.CTkEntry(side, placeholder_text="Search tools…  (Ctrl+F)",
                                         height=30, font=(FONT, 11), fg_color="#0a1119",
                                         border_color=BORDER)
        self.search_entry.pack(fill="x", padx=10, pady=(10, 2))
        self.search_entry.bind("<KeyRelease>", lambda event: self._render_nav())
        self.search_entry.bind(
            "<Escape>", lambda event: (self.search_entry.delete(0, "end"), self._render_nav()))
        self.bind("<Control-f>", lambda event: self.search_entry.focus_set())

        self.nav_scroll = ctk.CTkScrollableFrame(side, fg_color="transparent", width=210)
        self.nav_scroll.pack(fill="both", expand=True, padx=8, pady=2)

        self.nav_groups = [
            ("DASHBOARD", [("🏠", "Home", "home")]),
            ("CRYPTOGRAPHY", [
                ("🔑", "Password Strength", "strength"),
                ("🎲", "Password Generator", "generator"),
                ("🔍", "Breach Check", "breach"),
                ("🔢", "Hash Lab", "hash"),
                ("🔓", "Hash Cracker", "cracker"),
                ("🔁", "Encoder Suite", "encoder"),
                ("🎫", "JWT Inspector", "jwt"),
                ("🔐", "Authenticator (2FA)", "totp"),
                ("🔎", "Hash Identifier", "hashid"),
            ]),
            ("NETWORK", [
                ("📡", "Port Scanner", "ports"),
                ("🌍", "DNS Recon", "dns"),
                ("🌐", "Subdomain Scanner", "subdomains"),
                ("📍", "IP Intelligence", "ip"),
                ("🧱", "Security Headers", "headers"),
                ("🔒", "TLS Checker", "tls"),
                ("🏁", "Full Site Audit", "audit"),
            ]),
            ("THREAT INTEL", [
                ("📧", "Email Headers", "email"),
                ("🔗", "IOC Extractor", "ioc"),
                ("🔬", "File Inspector", "inspector"),
            ]),
            ("DATA & PRIVACY", [
                ("🖼️", "Steganography", "stego"),
                ("🗺️", "EXIF Metadata", "exif"),
                ("📄", "File Integrity", "integrity"),
                ("🔥", "File Shredder", "shred"),
            ]),
            ("ATTACK LAB", [
                ("⚡", "Brute Force Demo", "brute"),
                ("🎣", "Phishing Detector", "phish"),
                ("📊", "Log Analyzer", "logs"),
                ("👾", "Keylogger Sandbox", "sandbox"),
            ]),
            ("ACADEMY", [
                ("✅", "Hardening Checklist", "hardening"),
                ("🎓", "Security Quiz", "quiz"),
                ("ℹ️", "About", "about"),
            ]),
        ]
        self._render_nav()

        ctk.CTkLabel(side, text=f"v{VERSION} · local profile", font=(FONT, 9),
                     text_color="#4a5666").pack(pady=(0, 8))

    def _render_nav(self):
        query = self.search_entry.get().strip().lower()
        for child in self.nav_scroll.winfo_children():
            child.destroy()
        self.nav_buttons = {}
        for title, items in self.nav_groups:
            matches = [(icon, label, key) for icon, label, key in items
                       if not query or query in label.lower()]
            if not matches:
                continue
            ctk.CTkLabel(self.nav_scroll, text=title, font=(FONT, 9, "bold"),
                         text_color="#5c6b7c", anchor="w").pack(fill="x", padx=10, pady=(12, 2))
            for icon, label, key in matches:
                button = ctk.CTkButton(
                    self.nav_scroll, text=f"  {icon}   {label}", anchor="w", height=32,
                    corner_radius=8, fg_color="transparent", hover_color="#1b2735",
                    text_color=TEXT, font=(FONT, 12),
                    command=lambda k=key: self.show(k),
                )
                button.pack(fill="x", pady=1)
                self.nav_buttons[key] = button
        if self.current in self.nav_buttons:
            self.nav_buttons[self.current].configure(fg_color="#1b2735")

    def _build_status(self):
        bar = ctk.CTkFrame(self, height=26, corner_radius=0, fg_color=PANEL)
        bar.grid(row=2, column=0, columnspan=2, sticky="ew")
        bar.grid_propagate(False)
        self.pulse_label = ctk.CTkLabel(bar, text="●", font=(FONT, 10), text_color=ACCENT)
        self.pulse_label.pack(side="left", padx=(16, 4), pady=4)
        self.status_label = ctk.CTkLabel(bar, text="Ready.", font=(FONT, 10), text_color=MUTED,
                                         anchor="w")
        self.status_label.pack(side="left", pady=4)
        self._pulse_on = True
        ctk.CTkLabel(bar, text="Educational use only. No telemetry.", font=(FONT, 10),
                     text_color="#4a5666").pack(side="right", padx=16, pady=4)

    def set_status(self, text):
        self.status_label.configure(text=text)

    def _pulse(self):
        """Soft heartbeat on the status bar. Shows that the app is alive."""
        try:
            if not self.pulse_label.winfo_exists():
                return
            self.pulse_label.configure(text_color=ACCENT if self._pulse_on else "#0d3b2c")
            self._pulse_on = not self._pulse_on
        except Exception:
            return
        self.after(1100, self._pulse)

    def _count_up(self, label, target_text, duration=650):
        """Animate the leading number in a label from zero to its value."""
        import re as _re
        match = _re.match(r"^(\d+)(.*)$", str(target_text))
        if not match:
            label.configure(text=str(target_text))
            return
        target = int(match.group(1))
        rest = match.group(2)
        steps = 18
        delay = max(12, int(duration / steps))

        def tick(step=0):
            try:
                if not label.winfo_exists():
                    return
                if step >= steps:
                    label.configure(text=str(target_text))
                    return
                label.configure(text=f"{int(target * step / steps)}{rest}")
            except Exception:
                return
            self.after(delay, lambda: tick(step + 1))

        tick(0)

    def _toast(self, title, message):
        previous = getattr(self, "_toast_frame", None)
        if previous is not None:
            try:
                previous.destroy()
            except Exception:
                pass
        frame = ctk.CTkFrame(self, corner_radius=10, fg_color="#0f2a1e",
                             border_width=1, border_color=ACCENT)
        offset = 380

        def place_at(shift):
            try:
                if frame.winfo_exists():
                    frame.place(relx=1.0, x=-24 + shift, y=76, anchor="ne")
            except Exception:
                pass

        place_at(offset)
        ctk.CTkLabel(frame, text="★  ACHIEVEMENT UNLOCKED", font=(FONT, 9, "bold"),
                     text_color=ACCENT).pack(anchor="w", padx=14, pady=(10, 0))
        ctk.CTkLabel(frame, text=title, font=(FONT, 14, "bold"),
                     text_color=TEXT).pack(anchor="w", padx=14)
        ctk.CTkLabel(frame, text=message, font=(FONT, 10), text_color=MUTED,
                     wraplength=260, justify="left").pack(anchor="w", padx=14, pady=(0, 10))
        self._toast_frame = frame

        def slide_in(step=0, steps=9):
            if step > steps:
                return
            place_at(int(offset * (1 - step / steps)))
            self.after(14, lambda: slide_in(step + 1, steps))

        def slide_out(step=0, steps=9):
            if step >= steps:
                try:
                    frame.destroy()
                except Exception:
                    pass
                return
            place_at(int(offset * step / steps))
            self.after(14, lambda: slide_out(step + 1, steps))

        slide_in()
        self.after(4300, slide_out)

    # ------------------------------------------------------------------ helpers
    def _page(self, title, subtitle):
        frame = ctk.CTkScrollableFrame(self.content, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=18, pady=8)
        self._last_page = frame
        ctk.CTkLabel(frame, text=title, font=(FONT, 24, "bold"), text_color=TEXT,
                     anchor="w").pack(fill="x")
        ctk.CTkLabel(frame, text=subtitle, font=(FONT, 12), text_color=MUTED, anchor="w",
                     justify="left", wraplength=820).pack(fill="x", pady=(2, 10))
        return frame

    def _card(self, parent, title=None):
        card = ctk.CTkFrame(parent, corner_radius=12, fg_color=CARD, border_width=1,
                            border_color=BORDER)
        card.pack(fill="x", pady=6)
        if title:
            ctk.CTkLabel(card, text=title, font=(FONT, 12, "bold"), text_color=TEXT,
                         anchor="w").pack(fill="x", padx=14, pady=(10, 0))
        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=14, pady=(6, 12))
        return body

    def _row(self, parent):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=4)
        return row

    def _output(self, parent, height=200):
        box = ctk.CTkTextbox(parent, height=height, font=(MONO, 11), fg_color="#0a1119",
                             text_color="#c9d1d9", border_width=1, border_color=BORDER,
                             corner_radius=8)
        box.pack(fill="x", pady=(6, 2))
        return box

    def _award(self, module, xp=20, summary="", achievement=None):
        unlocked = profile.record(module, xp, summary)
        if achievement:
            item = profile.award_achievement(achievement)
            if item:
                unlocked.append(item)
        self._refresh_header()
        text = f"{module}: +{xp} XP"
        if unlocked:
            text += "   ★ Unlocked: " + ", ".join(a[0] for a in unlocked)
            self._toast(unlocked[0][0], unlocked[0][1])
        self.set_status(text)

    def _refresh_header(self):
        data = profile.summary()
        span = max(data["rank_ceil"] - data["rank_floor"], 1)
        target = min(1.0, max(0.0, (data["xp"] - data["rank_floor"]) / span))
        start = getattr(self, "_xp_shown", 0.0)
        steps = 16

        def tick(step=0):
            try:
                if not self.xp_bar.winfo_exists():
                    return
                if step >= steps:
                    self.xp_bar.set(target)
                    self._xp_shown = target
                    return
                self.xp_bar.set(start + (target - start) * step / steps)
            except Exception:
                return
            self.after(18, lambda: tick(step + 1))

        tick(0)
        self.rank_label.configure(text=f"{data['rank']} · {data['xp']} XP")

    def _task(self, work, on_done, on_log=None):
        """Run work(log) in a thread. All callbacks run on the UI thread."""
        messages = queue.Queue()
        state = {"done": False, "result": None}

        def runner():
            try:
                state["result"] = work(messages.put)
            except Exception as exc:
                state["result"] = {"error": str(exc)}
            state["done"] = True

        threading.Thread(target=runner, daemon=True).start()

        def poll():
            while True:
                try:
                    message = messages.get_nowait()
                except queue.Empty:
                    break
                if on_log:
                    on_log(message)
            if state["done"]:
                on_done(state["result"])
            else:
                self.after(80, poll)

        self.after(80, poll)

    def show(self, key):
        builder = getattr(self, f"page_{key}", None)
        if not builder:
            return
        for child in self.content.winfo_children():
            child.destroy()
        for k, button in self.nav_buttons.items():
            button.configure(fg_color="#1b2735" if k == key else "transparent")
        self.current = key
        builder()
        if getattr(self, "_last_page", None) is not None:
            self._slide_page(self._last_page)

    def _slide_page(self, frame):
        """Slide a new page in from the right edge."""
        steps = 8

        def step(index=0):
            try:
                if not frame.winfo_exists():
                    return
                if index >= steps:
                    frame.pack_configure(padx=18, pady=8)
                    return
                shift = int(42 * (1 - index / steps))
                frame.pack_configure(padx=18 + shift, pady=8)
            except Exception:
                return
            self.after(14, lambda: step(index + 1))

        step(0)

    # ------------------------------------------------------------------ home
    def page_home(self):
        data = profile.summary()
        page = self._page("Operations Dashboard",
                          "Your training profile, the daily mission and live activity. "
                          "All progress is stored on this computer only.")

        stats = ctk.CTkFrame(page, fg_color="transparent")
        stats.pack(fill="x")
        for column in range(4):
            stats.grid_columnconfigure(column, weight=1)
        cards = [
            (str(data["xp"]), "TOTAL XP", f"Rank: {data['rank']}", ACCENT),
            (f"{data['modules_used']} / {data['total_modules']}", "MODULES USED", "Explore the lab", BLUE),
            (f"{data['achievement_count']} / {data['total_achievements']}", "ACHIEVEMENTS", "Mission Mode", PURPLE),
            (str(data["streak"]), "DAY STREAK", f"{data['days']} active days", WARN),
        ]
        for index, (value, label, sub, color) in enumerate(cards):
            box = ctk.CTkFrame(stats, corner_radius=12, fg_color=CARD, border_width=1,
                               border_color=BORDER)
            box.grid(row=0, column=index, sticky="nsew", padx=(0 if index == 0 else 6, 0))
            value_label = ctk.CTkLabel(box, text=value, font=(FONT, 26, "bold"), text_color=color)
            value_label.pack(pady=(12, 0))
            self._count_up(value_label, value)
            ctk.CTkLabel(box, text=label, font=(FONT, 9, "bold"), text_color=MUTED).pack()
            ctk.CTkLabel(box, text=sub, font=(FONT, 10), text_color=MUTED).pack(pady=(0, 12))

        mission = self._card(page, "🎯  Today's mission")
        ctk.CTkLabel(mission, text=profile.daily_mission(), font=(FONT, 13), text_color=TEXT,
                     wraplength=780, justify="left", anchor="w").pack(fill="x", pady=(0, 4))

        quick = self._card(page, "⚡  Quick start")
        row = ctk.CTkFrame(quick, fg_color="transparent")
        row.pack(fill="x")
        shortcuts = [
            ("Run a site audit", "audit", ACCENT),
            ("Take the quiz", "quiz", BLUE),
            ("Test a password", "strength", PURPLE),
            ("Read the logs", "logs", WARN),
        ]
        for label, key, color in shortcuts:
            ctk.CTkButton(row, text=label, fg_color=color, hover_color=BORDER,
                          text_color="#04120c", font=(FONT, 12, "bold"), height=34,
                          command=lambda k=key: self.show(k)).pack(side="left", padx=(0, 8))

        achievements = self._card(page, f"🏅  Achievements  ({data['achievement_count']}/{data['total_achievements']})")
        unlocked = {item[0] for item in data["achievements"]}
        grid = ctk.CTkFrame(achievements, fg_color="transparent")
        grid.pack(fill="x")
        for column in range(3):
            grid.grid_columnconfigure(column, weight=1)
        for index, (key, (name, desc)) in enumerate(profile.ACHIEVEMENTS.items()):
            got = name in unlocked
            cell = ctk.CTkFrame(grid, fg_color="#0e1620" if got else "#0b1017",
                                corner_radius=8, border_width=1,
                                border_color=ACCENT if got else BORDER)
            cell.grid(row=index // 3, column=index % 3, sticky="nsew", padx=3, pady=3)
            ctk.CTkLabel(cell, text=("✅ " if got else "🔒 ") + name, font=(FONT, 11, "bold"),
                         text_color=TEXT if got else MUTED, anchor="w").pack(fill="x", padx=8, pady=(6, 0))
            ctk.CTkLabel(cell, text=desc, font=(FONT, 9), text_color=MUTED, anchor="w",
                         wraplength=210, justify="left").pack(fill="x", padx=8, pady=(0, 6))

        activity = self._card(page, "🕘  Recent activity")
        if data["history"]:
            lines = []
            for entry in data["history"]:
                lines.append(f"{entry['date']}  ·  {entry['module']}  ·  {entry['summary']}")
            ctk.CTkLabel(activity, text="\n".join(lines), font=(MONO, 10), text_color=MUTED,
                         anchor="w", justify="left").pack(fill="x")
        else:
            ctk.CTkLabel(activity, text="No activity yet. Pick a module on the left and start.",
                         font=(FONT, 11), text_color=MUTED, anchor="w").pack(fill="x")

        system = self._card(page, "🩺  System check")
        dependencies = []
        for module_name, label in (("customtkinter", "customtkinter"), ("PIL", "Pillow"),
                                   ("requests", "requests"), ("bcrypt", "bcrypt")):
            try:
                __import__(module_name)
                dependencies.append(f"{label} OK")
            except Exception:
                dependencies.append(f"{label} MISSING")
        ctk.CTkLabel(
            system,
            text=(f"Python {platform.python_version()} on {platform.system()}  ·  "
                  + "  ·  ".join(dependencies)
                  + f"\nHardening checklist: {data['checklist_done']}/{data['checklist_total']}"
                  + f"\nProfile: {profile.PROFILE_PATH}"),
            font=(MONO, 10), text_color=MUTED, anchor="w", justify="left").pack(fill="x")

        ctk.CTkLabel(page, text="Cyber Lab PRO is for learning and for testing systems you own "
                                "or have permission to test.",
                     font=(FONT, 10), text_color="#4a5666", anchor="w").pack(fill="x", pady=(4, 10))

    # ------------------------------------------------------------------ crypto
    def page_strength(self):
        page = self._page("Password Strength Lab",
                          "Entropy, pattern checks and a crack-time estimate at 10 billion guesses per second.")
        body = self._card(page, "Check a password")
        entry = ctk.CTkEntry(body, placeholder_text="Type a password to analyse", height=38,
                             font=(MONO, 13))
        entry.pack(fill="x")
        entry.bind("<Return>", lambda event: run())
        result = self._card(page, "Result")
        verdict = ctk.CTkLabel(result, text="Waiting for input...", font=(FONT, 22, "bold"),
                               text_color=MUTED, anchor="w")
        verdict.pack(fill="x")
        meter = ctk.CTkProgressBar(result, height=10, progress_color=ACCENT, fg_color="#1b2735")
        meter.pack(fill="x", pady=6)
        meter.set(0)
        details = self._output(result, 210)

        def run():
            password = entry.get()
            data = strength_checker.analyze_strength(password)
            colors = {"WEAK": DANGER, "MEDIUM": WARN, "STRONG": ACCENT}
            verdict.configure(text=f"{data['grade']}  ·  {data['score']}/100",
                              text_color=colors.get(data["grade"], MUTED))
            meter.configure(progress_color=colors.get(data["grade"], ACCENT))
            meter.set(data["score"] / 100)
            details.delete("1.0", "end")
            details.insert("end", f"Length:        {data['length']}\n")
            details.insert("end", f"Entropy:       {data['entropy']:.1f} bits\n")
            details.insert("end", f"Crack time:    {data['crack_time']}\n")
            details.insert("end", f"Advice:        {data['advice']}\n\n")
            for label, ok in data["checks"]:
                details.insert("end", f"{'PASS' if ok else 'MISS'}  {label}\n")
            if data["warnings"]:
                details.insert("end", "\nWarnings:\n")
                for warning in data["warnings"]:
                    details.insert("end", f"  - {warning}\n")
            self._award("Password Strength", 20, f"{data['grade']} password ({data['length']} chars)")

        ctk.CTkButton(body, text="Analyse password", height=34, fg_color=ACCENT,
                      text_color="#04120c", font=(FONT, 12, "bold"), command=lambda: run()).pack(anchor="w", pady=(8, 0))

    def page_generator(self):
        page = self._page("Password Generator",
                          "Random values come from the secrets module (cryptographically strong).")
        body = self._card(page, "Build a credential")
        row = self._row(body)
        ctk.CTkLabel(row, text="Length", text_color=MUTED).pack(side="left")
        length = ctk.CTkSlider(row, from_=8, to=64, number_of_steps=56, width=260)
        length.set(20)
        length.pack(side="left", padx=10)
        length_value = ctk.CTkLabel(row, text="20", text_color=TEXT, width=30)
        length_value.pack(side="left")
        length.configure(command=lambda value: length_value.configure(text=str(int(value))))
        row2 = self._row(body)
        symbols = ctk.CTkSwitch(row2, text="Symbols")
        symbols.select()
        symbols.pack(side="left", padx=(0, 16))
        numbers = ctk.CTkSwitch(row2, text="Numbers")
        numbers.select()
        numbers.pack(side="left")

        output = ctk.CTkEntry(body, height=44, font=(MONO, 15), justify="center")
        output.pack(fill="x", pady=10)

        def make_password():
            value = password_generator.generate_password(int(length.get()), bool(symbols.get()), bool(numbers.get()))
            output.delete(0, "end")
            output.insert(0, value)
            self._award("Password Generator", 15, "Generated a random password", "keymaster")

        def make_phrase():
            value = password_generator.generate_passphrase()
            output.delete(0, "end")
            output.insert(0, value)
            self._award("Password Generator", 15, "Generated a passphrase", "keymaster")

        def copy():
            self.clipboard_clear()
            self.clipboard_append(output.get())
            self.set_status("Copied to clipboard.")

        buttons = self._row(body)
        ctk.CTkButton(buttons, text="Generate password", fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=make_password).pack(side="left", padx=(0, 8))
        ctk.CTkButton(buttons, text="Generate passphrase", fg_color=BLUE,
                      font=(FONT, 12, "bold"), command=make_phrase).pack(side="left", padx=(0, 8))
        ctk.CTkButton(buttons, text="Copy", fg_color=BORDER, command=copy).pack(side="left")

        tip = self._card(page, "Why passphrases?")
        ctk.CTkLabel(tip, text="Five random words give about 60-70 bits of entropy and are easier to "
                               "type and remember than a short symbol soup. Length wins.",
                     font=(FONT, 11), text_color=MUTED, wraplength=780, justify="left",
                     anchor="w").pack(fill="x")

    def page_hash(self):
        page = self._page("Hash Lab",
                          "Compare hash algorithms and see which ones are safe for passwords.")
        body = self._card(page, "Generate hashes")
        entry = ctk.CTkEntry(body, placeholder_text="Text to hash", height=38)
        entry.pack(fill="x")
        output = self._output(body, 260)

        def run():
            text = entry.get()
            if not text:
                self.set_status("Enter text first.")
                return
            output.delete("1.0", "end")
            for row in hash_generator.get_hashes(text):
                output.insert("end", f"{row['algo']}\n{row['hash']}\n  -> {row['status']}\n\n")
            self._award("Hash Lab", 20, f"Hashed {len(text)} characters")

        entry.bind("<Return>", lambda event: run())
        ctk.CTkButton(body, text="Generate", fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=lambda: run()).pack(anchor="w", pady=(8, 0))

    def page_hashid(self):
        page = self._page("Hash Identifier",
                          "Paste a hash. The tool names the likely algorithms from the format and length, offline.")
        body = self._card(page, "Hash value")
        entry = ctk.CTkEntry(body, placeholder_text="e.g. 5f4dcc3b5aa765d61d8327deb882cf99",
                             height=38, font=(MONO, 12))
        entry.pack(fill="x")
        verdict = ctk.CTkLabel(body, text="", font=(FONT, 16, "bold"), anchor="w",
                               wraplength=780, justify="left")
        verdict.pack(fill="x", pady=6)
        output = self._output(body, 230)

        def run():
            data = hash_id.identify(entry.get())
            output.delete("1.0", "end")
            if "error" in data:
                verdict.configure(text=data["error"], text_color=WARN)
                return
            if data["candidates"]:
                top = data["candidates"][0]
                verdict.configure(text=f"Most likely: {top['name']}  ·  {data['length']} characters",
                                  text_color=ACCENT)
            else:
                verdict.configure(text="No common hash matched.", text_color=WARN)
            for item in data["candidates"]:
                output.insert("end", f"{item['name']:<26} {item['confidence']:<7} {item['note']}\n")
            if data["notes"]:
                output.insert("end", "\nNotes\n" + "\n".join("  - " + n for n in data["notes"]))
            self._award("Hash Identifier", 15, "Identified a hash format", "fingerprinter")

        entry.bind("<Return>", lambda event: run())
        ctk.CTkButton(body, text="Identify hash", fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=lambda: run()).pack(anchor="w", pady=(4, 0))

        tip = self._card(page, "Why the format matters")
        ctk.CTkLabel(tip, text="Unsalted MD5 and SHA-1 are fast to crack with a wordlist. For passwords "
                              "use bcrypt, scrypt or Argon2 with a random salt. A hash is not encryption: "
                              "you cannot reverse it, only guess the input.",
                     font=(FONT, 11), text_color=MUTED, wraplength=780, justify="left",
                     anchor="w").pack(fill="x")

    def page_cracker(self):
        page = self._page("Hash Cracker",
                          "Dictionary attack against unsalted hashes. MD5, SHA-1, SHA-256 and SHA-512 are detected automatically.")
        body = self._card(page, "Attack a hash")
        row = self._row(body)
        target = ctk.CTkEntry(row, placeholder_text="Paste a hex hash", height=36)
        target.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(body, text="Wordlist", text_color=MUTED, anchor="w").pack(fill="x", pady=(8, 0))
        row2 = self._row(body)
        wordlist = ctk.CTkEntry(row2, height=34)
        wordlist.insert(0, hash_cracker.DEFAULT_WORDLIST)
        wordlist.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(row2, text="Browse", width=80, fg_color=BORDER,
                      command=lambda: _pick_into(wordlist)).pack(side="left", padx=(6, 0))
        result = ctk.CTkLabel(body, text="Ready.", font=(FONT, 13), text_color=MUTED, anchor="w")
        result.pack(fill="x", pady=8)

        def _pick_into(entry_widget):
            path = _read_file_dialog()
            if path:
                entry_widget.delete(0, "end")
                entry_widget.insert(0, path)

        def run():
            value = target.get().strip()
            if not value:
                self.set_status("Paste a hash first.")
                return
            result.configure(text="Working...", text_color=MUTED)
            words = hash_cracker.load_wordlist(wordlist.get().strip())
            self._task(lambda log: hash_cracker.crack_hash(value, words), done)

        def done(data):
            if "error" in data:
                result.configure(text=data["error"], text_color=DANGER)
                return
            if data.get("found"):
                result.configure(text=f"CRACKED: '{data['password']}'  ({data['algo']}, "
                                      f"{data['attempts']} guesses, {data['elapsed']}s)",
                                 text_color=ACCENT)
                self._award("Hash Cracker", 35, f"Recovered a {data['algo']} hash", "cracker")
            else:
                result.configure(text=f"Not found after {data['attempts']} guesses. "
                                      f"Try a bigger wordlist.", text_color=WARN)
                self._award("Hash Cracker", 15, "Ran a dictionary attack")

        ctk.CTkButton(body, text="Start attack", fg_color=DANGER, font=(FONT, 12, "bold"),
                      command=lambda: run()).pack(anchor="w")

    def page_encoder(self):
        page = self._page("Encoder Suite",
                          "Base64, hex, URL, binary, ROT13 and reverse, plus an auto-decoder.")
        body = self._card(page, "Input")
        source = ctk.CTkTextbox(body, height=110, font=(MONO, 12), fg_color="#0a1119",
                                border_width=1, border_color=BORDER)
        source.pack(fill="x")
        result = ctk.CTkTextbox(body, height=110, font=(MONO, 12), fg_color="#0a1119",
                                border_width=1, border_color=BORDER)
        result.pack(fill="x", pady=6)

        actions = [
            ("Base64 +", encoder.encode_b64), ("Base64 -", encoder.decode_b64),
            ("Hex +", encoder.encode_hex), ("Hex -", encoder.decode_hex),
            ("URL +", encoder.encode_url), ("URL -", encoder.decode_url),
            ("Binary +", encoder.encode_binary), ("Binary -", encoder.decode_binary),
            ("ROT13", encoder.rot13), ("Reverse", encoder.reverse_text),
        ]
        grid = ctk.CTkFrame(body, fg_color="transparent")
        grid.pack(fill="x")
        for index, (label, func) in enumerate(actions):
            ctk.CTkButton(grid, text=label, width=96, height=30, fg_color="#1b2735",
                          command=lambda f=func: apply(f)).grid(
                row=index // 5, column=index % 5, padx=3, pady=3, sticky="w")

        def apply(func):
            text = source.get("1.0", "end-1c")
            result.delete("1.0", "end")
            result.insert("1.0", func(text))
            self._award("Encoder Suite", 10, "Encoded or decoded text")

        def auto():
            text = source.get("1.0", "end-1c")
            found = encoder.auto_decode(text)
            result.delete("1.0", "end")
            result.insert("1.0", f"[detected: {found['algo']}]\n{found['result']}")
            self._award("Encoder Suite", 12, f"Auto-decoded as {found['algo']}")

        ctk.CTkButton(body, text="Auto detect & decode", fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=auto).pack(anchor="w", pady=(8, 0))

    def page_jwt(self):
        page = self._page("JWT Inspector",
                          "Decode a JSON Web Token and check for weak algorithms, missing expiry and leaked data.")
        body = self._card(page, "Token")
        token = ctk.CTkTextbox(body, height=90, font=(MONO, 11), fg_color="#0a1119",
                               border_width=1, border_color=BORDER)
        token.pack(fill="x")
        found = ctk.CTkLabel(body, text="", font=(FONT, 12, "bold"), anchor="w")
        found.pack(fill="x", pady=4)
        output = self._output(body, 320)

        def run():
            data = jwt_inspector.inspect_jwt(token.get("1.0", "end-1c"))
            output.delete("1.0", "end")
            if "error" in data:
                found.configure(text=data["error"], text_color=DANGER)
                return
            issues = data["issues"]
            found.configure(text=(f"Algorithm: {data['algorithm']} · "
                                  + ("issues found" if issues else "no obvious issues")),
                            text_color=WARN if issues else ACCENT)
            output.insert("end", "HEADER\n" + json.dumps(data["header"], indent=2))
            output.insert("end", "\n\nPAYLOAD\n" + json.dumps(data["payload"], indent=2, default=str))
            output.insert("end", "\n\nISSUES\n" + ("\n".join(" - " + i for i in issues) if issues else " None."))
            self._award("JWT Inspector", 20, f"Inspected a {data['algorithm']} token")

        ctk.CTkButton(body, text="Inspect token", fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=lambda: run()).pack(anchor="w")

    def page_totp(self):
        page = self._page("Authenticator (2FA)",
                          "Generate six-digit two-factor codes on this computer. Paste a Base32 secret "
                          "or a full otpauth:// link. Codes rotate every 30 seconds.")
        body = self._card(page, "Secret key")
        entry = ctk.CTkEntry(body, placeholder_text="JBSWY3DPEHPK3PXP  or  otpauth://totp/...",
                             height=38, font=(MONO, 12))
        entry.pack(fill="x")
        hint = ctk.CTkLabel(body, text="Tip: the demo key below is public. Never paste a real key "
                                      "into a shared machine.",
                            font=(FONT, 10), text_color=MUTED, anchor="w",
                            wraplength=780, justify="left")
        hint.pack(fill="x", pady=(4, 0))

        code_card = self._card(page, "Your current code")
        code = ctk.CTkLabel(code_card, text="--- ---", font=(MONO, 44, "bold"),
                            text_color=ACCENT)
        code.pack(pady=(4, 0))
        seconds = ctk.CTkLabel(code_card, text="", font=(FONT, 11), text_color=MUTED)
        seconds.pack()
        bar = ctk.CTkProgressBar(code_card, height=8, progress_color=ACCENT, fg_color="#1b2735")
        bar.pack(fill="x", pady=(6, 2))
        bar.set(0)
        state = {"awarded": False}

        def copy_code():
            value = code.cget("text").replace(" ", "")
            if value.isdigit():
                self.clipboard_clear()
                self.clipboard_append(value)
                self.set_status("Code copied to clipboard.")

        def tick():
            if self.current != "totp" or not code.winfo_exists():
                return
            secret = entry.get().strip()
            if secret:
                try:
                    code.configure(text=totp_tool.generate(secret))
                    left = totp_tool.seconds_left()
                    seconds.configure(text=f"New code in {left}s", text_color=MUTED)
                    bar.configure(progress_color=DANGER if left <= 5 else ACCENT)
                    bar.set(left / 30)
                    hint.configure(text="Codes are computed locally with HMAC-SHA1 (RFC 6238).",
                                   text_color=MUTED)
                    if not state["awarded"]:
                        state["awarded"] = True
                        self._award("Authenticator", 15, "Generated a 2FA code", "timekeeper")
                except totp_tool.TotpError as exc:
                    code.configure(text="--- ---")
                    hint.configure(text=str(exc), text_color=DANGER)
                    bar.set(0)
                    seconds.configure(text="")
            else:
                code.configure(text="--- ---")
                bar.set(0)
                seconds.configure(text="")
            self.after(250, tick)

        buttons = self._row(body)
        ctk.CTkButton(buttons, text="Copy code", fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=copy_code).pack(side="left", padx=(0, 8))

        def load_demo():
            entry.delete(0, "end")
            entry.insert(0, "JBSWY3DPEHPK3PXP")

        ctk.CTkButton(buttons, text="Load demo key", fg_color=BORDER,
                      command=load_demo).pack(side="left")
        tick()

    # ------------------------------------------------------------------ network
    def page_ports(self):
        page = self._page("Port Scanner",
                          "Threaded TCP connect scan with service names and light banners. Scan only hosts you own.")
        body = self._card(page, "Target")
        row = self._row(body)
        target = ctk.CTkEntry(row, placeholder_text="127.0.0.1", height=36)
        target.pack(side="left", fill="x", expand=True)
        ports = ctk.CTkEntry(row, width=180, height=36)
        ports.insert(0, "top")
        ports.pack(side="left", padx=(6, 6))
        ctk.CTkButton(row, text="Scan", fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), width=90, command=lambda: run()).pack(side="left")
        ctk.CTkLabel(body, text="Ports: 'top', '80,443' or '1-1024'.", text_color=MUTED,
                     font=(FONT, 10), anchor="w").pack(fill="x", pady=(4, 0))
        output = self._output(body, 300)

        def run():
            host = target.get().strip() or "127.0.0.1"
            spec = ports.get().strip() or "top"
            output.delete("1.0", "end")
            self.set_status(f"Scanning {host}...")
            try:
                port_list = port_scanner.parse_ports(spec)
            except Exception:
                output.insert("end", "Invalid port list.\n")
                return
            self._task(
                lambda log: port_scanner.scan_target(host, port_list, log_callback=log),
                done,
                on_log=lambda message: (output.insert("end", message + "\n"), output.see("end")),
            )

        def done(open_ports):
            if isinstance(open_ports, dict) and "error" in open_ports:
                output.insert("end", open_ports["error"] + "\n")
                return
            self._award("Port Scanner", 25, f"Scanned {len(open_ports)} open ports")

    def page_dns(self):
        page = self._page("DNS Recon",
                          "A, AAAA, MX, NS, TXT and CNAME records, resolved with a small built-in DNS client.")
        body = self._card(page, "Domain")
        row = self._row(body)
        domain = ctk.CTkEntry(row, placeholder_text="example.com", height=36)
        domain.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(row, text="Resolve", width=100, fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=lambda: run()).pack(side="left", padx=(6, 0))
        output = self._output(body, 320)

        def run():
            name = domain.get().strip()
            if not name:
                return
            output.delete("1.0", "end")
            output.insert("end", "Resolving...\n")
            self._task(lambda log: dns_recon.resolve_domain(name), done)

        def done(data):
            output.delete("1.0", "end")
            if "error" in data:
                output.insert("end", data["error"])
                return
            output.insert("end", f"Domain: {data['domain']}\n")
            if data.get("reverse"):
                output.insert("end", f"Reverse DNS: {data['reverse']}\n")
            if data.get("mail_provider"):
                output.insert("end", f"Mail provider: {data['mail_provider']}\n")
            output.insert("end", "\n")
            for rtype, records in data["records"].items():
                output.insert("end", f"[{rtype}] {len(records)} record(s)\n")
                for record in records:
                    output.insert("end", f"   {record['value']}  (ttl {record['ttl']})\n")
            if data.get("errors"):
                output.insert("end", "\nNotes: " + "; ".join(f"{k}: {v}" for k, v in data["errors"].items()))
            self._award("DNS Recon", 25, f"Resolved {data['domain']}")

        domain.bind("<Return>", lambda event: run())

    def page_ip(self):
        page = self._page("IP Intelligence",
                          "Geolocation, ISP and ASN data from ip-api.com. Leave the field empty to look up your own IP.")
        body = self._card(page, "Address")
        row = self._row(body)
        address = ctk.CTkEntry(row, placeholder_text="8.8.8.8 or leave empty", height=36)
        address.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(row, text="Look up", width=100, fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=lambda: run()).pack(side="left", padx=(6, 0))
        output = self._output(body, 240)

        def run():
            output.delete("1.0", "end")
            output.insert("end", "Looking up...\n")
            self._task(lambda log: ip_info.get_ip_info(address.get().strip()), done)

        def done(data):
            output.delete("1.0", "end")
            for key, value in data.items():
                output.insert("end", f"{key:<16} {value}\n")
            self._award("IP Intelligence", 20, "Looked up an IP address")

    def page_headers(self):
        page = self._page("Security Headers",
                          "Checks six HTTP security headers, cookie flags and technology leaks.")
        body = self._card(page, "URL")
        row = self._row(body)
        url = ctk.CTkEntry(row, placeholder_text="https://example.com", height=36)
        url.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(row, text="Scan", width=90, fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=lambda: run()).pack(side="left", padx=(6, 0))
        grade_label = ctk.CTkLabel(body, text="", font=(FONT, 28, "bold"), anchor="w")
        grade_label.pack(fill="x", pady=4)
        output = self._output(body, 260)

        def run():
            value = url.get().strip()
            if not value:
                return
            output.delete("1.0", "end")
            output.insert("end", "Scanning...\n")
            self._task(lambda log: header_scan.scan_headers(value), done)

        def done(data):
            output.delete("1.0", "end")
            if "error" in data:
                grade_label.configure(text="")
                output.insert("end", data["error"])
                return
            color = ACCENT if data["score"] >= 75 else (WARN if data["score"] >= 40 else DANGER)
            grade_label.configure(text=f"Grade {data['grade']}  ·  {data['score']}/100", text_color=color)
            output.insert("end", f"Final URL: {data['url']}  (HTTP {data['status']})\n\n")
            for row in data["results"]:
                mark = "PASS" if row["status"] == "pass" else ("WARN" if row["status"] == "warn" else "FAIL")
                output.insert("end", f"[{mark}] {row['header']}\n        {row['value']}\n")
            if data["leaks"]:
                output.insert("end", "\nLeaks:\n" + "\n".join("  - " + item for item in data["leaks"]))
            if data["cookie_issues"]:
                output.insert("end", "\nCookies:\n" + "\n".join("  - " + item for item in data["cookie_issues"]))
            self._award("Security Headers", 25, f"Header grade {data['grade']}")

        url.bind("<Return>", lambda event: run())

    def page_tls(self):
        page = self._page("TLS Checker",
                          "Certificate dates, issuer, SAN list, protocol and cipher. Expiry is the number teams miss.")
        body = self._card(page, "Host")
        row = self._row(body)
        host = ctk.CTkEntry(row, placeholder_text="example.com", height=36)
        host.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(row, text="Check", width=90, fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=lambda: run()).pack(side="left", padx=(6, 0))
        output = self._output(body, 300)

        def run():
            value = host.get().strip()
            if not value:
                return
            output.delete("1.0", "end")
            output.insert("end", "Connecting...\n")
            self._task(lambda log: tls_checker.check_tls(value), done)

        def done(data):
            output.delete("1.0", "end")
            if "error" in data:
                output.insert("end", data["error"])
                return
            output.insert("end", f"Host:        {data['host']}:{data['port']}\n")
            output.insert("end", f"Subject:     {data['subject']}\n")
            output.insert("end", f"Issuer:      {data['issuer']}\n")
            output.insert("end", f"Valid:       {data['not_before']}  ->  {data['not_after']}\n")
            output.insert("end", f"Days left:   {data['days_left']}\n")
            output.insert("end", f"Protocol:    {data['version']}  ({data['cipher']}, {data['bits']} bit)\n")
            output.insert("end", f"Names:       {', '.join(data['san'][:8])}\n")
            if data["issues"]:
                output.insert("end", "\nIssues:\n" + "\n".join("  - " + i for i in data["issues"]))
            self._award("TLS Checker", 25, f"Certificate valid for {data['days_left']} days")

        host.bind("<Return>", lambda event: run())

    def page_audit(self):
        page = self._page("Full Site Audit",
                          "One click combines security headers, TLS, HTTPS redirect, security.txt and information leaks.")
        body = self._card(page, "Domain")
        last = {"data": None}
        row = self._row(body)
        domain = ctk.CTkEntry(row, placeholder_text="example.com", height=36)
        domain.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(row, text="Audit", width=90, fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=lambda: run()).pack(side="left", padx=(6, 6))
        ctk.CTkButton(row, text="Export", width=90, fg_color="#1b2735",
                      command=lambda: export()).pack(side="left")
        score_label = ctk.CTkLabel(body, text="", font=(FONT, 34, "bold"), anchor="w")
        score_label.pack(fill="x", pady=(8, 0))
        meter = ctk.CTkProgressBar(body, height=10, progress_color=ACCENT, fg_color="#1b2735")
        meter.pack(fill="x", pady=6)
        meter.set(0)
        output = self._output(body, 300)

        def run():
            value = domain.get().strip()
            if not value:
                return
            output.delete("1.0", "end")
            output.insert("end", "Running a full audit. This can take a few seconds...\n")
            self._task(lambda log: site_audit.audit_site(value), done)

        def done(data):
            output.delete("1.0", "end")
            if "error" in data:
                output.insert("end", data["error"])
                return
            last["data"] = data
            color = ACCENT if data["score"] >= 75 else (WARN if data["score"] >= 40 else DANGER)
            score_label.configure(text=f"{data['grade']}  ·  {data['score']}/100", text_color=color)
            meter.configure(progress_color=color)
            meter.set(data["score"] / 100)
            for section in data["sections"]:
                output.insert("end", f"[{section['points']}/{section['max']}] {section['name']}\n")
                output.insert("end", f"    {section['detail']}\n")
            if data["findings"]:
                output.insert("end", "\nFix list:\n")
                for finding in data["findings"]:
                    output.insert("end", f"  - {finding}\n")
            self._award("Site Audit", 45, f"{data['domain']} scored {data['score']}/100", "auditor")

        def export():
            data = last["data"]
            if not data:
                self.set_status("Run an audit before you export.")
                return
            path = filedialog.asksaveasfilename(
                title="Save audit report", defaultextension=".md",
                initialfile=f"site-audit-{data['domain']}.md",
                filetypes=[("Markdown", "*.md"), ("JSON", "*.json")])
            if not path:
                return
            try:
                if path.lower().endswith(".json"):
                    content = json.dumps(data, indent=2)
                else:
                    lines = [f"# Site audit: {data['domain']}", "",
                             f"**Score:** {data['score']}/100 (grade {data['grade']})", ""]
                    for section in data["sections"]:
                        lines.append(f"## {section['name']} ({section['points']}/{section['max']})")
                        lines.append(section["detail"])
                        lines.append("")
                    if data["findings"]:
                        lines.append("## Fix list")
                        lines.extend(f"- {item}" for item in data["findings"])
                    content = "\n".join(lines) + "\n"
                with open(path, "w", encoding="utf-8") as handle:
                    handle.write(content)
                self.set_status(f"Report saved: {path}")
            except Exception as exc:
                self.set_status(f"Cannot save report: {exc}")

        domain.bind("<Return>", lambda event: run())

    # ------------------------------------------------------------------ data
    def page_stego(self):
        page = self._page("Steganography",
                          "Hide text in the least significant bits of a PNG or BMP image. JPEG destroys the data.")
        tabs = ctk.CTkTabview(page, fg_color=CARD)
        tabs.pack(fill="x", pady=4)
        hide_tab = tabs.add("Hide")
        reveal_tab = tabs.add("Reveal")

        ctk.CTkLabel(hide_tab, text="Cover image", text_color=MUTED, anchor="w").pack(fill="x")
        image_row = ctk.CTkFrame(hide_tab, fg_color="transparent")
        image_row.pack(fill="x")
        image_path = ctk.CTkEntry(image_row, height=34)
        image_path.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(image_row, text="Browse", width=80, fg_color=BORDER,
                      command=lambda: pick(image_path, "image")).pack(side="left", padx=(6, 0))

        ctk.CTkLabel(hide_tab, text="Secret message", text_color=MUTED, anchor="w").pack(fill="x", pady=(8, 0))
        message = ctk.CTkTextbox(hide_tab, height=90, fg_color="#0a1119", border_width=1,
                                 border_color=BORDER)
        message.pack(fill="x")
        ctk.CTkLabel(hide_tab, text="Output file", text_color=MUTED, anchor="w").pack(fill="x", pady=(8, 0))
        output_row = ctk.CTkFrame(hide_tab, fg_color="transparent")
        output_row.pack(fill="x")
        output_path = ctk.CTkEntry(output_row, height=34)
        output_path.insert(0, "stego_output.png")
        output_path.pack(side="left", fill="x", expand=True)
        hide_result = ctk.CTkLabel(hide_tab, text="", text_color=MUTED, anchor="w")
        hide_result.pack(fill="x", pady=6)

        def hide():
            result = stego.hide_text(image_path.get().strip(),
                                     message.get("1.0", "end-1c").strip(),
                                     output_path.get().strip() or "stego_output.png")
            hide_result.configure(text=result,
                                  text_color=ACCENT if result.startswith("Saved") else DANGER)
            if result.startswith("Saved"):
                self._award("Steganography", 30, "Hid text inside an image", "ghost")

        ctk.CTkButton(hide_tab, text="Hide message", fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=hide).pack(anchor="w")

        ctk.CTkLabel(reveal_tab, text="Stego image", text_color=MUTED, anchor="w").pack(fill="x")
        reveal_row = ctk.CTkFrame(reveal_tab, fg_color="transparent")
        reveal_row.pack(fill="x")
        reveal_path = ctk.CTkEntry(reveal_row, height=34)
        reveal_path.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(reveal_row, text="Browse", width=80, fg_color=BORDER,
                      command=lambda: pick(reveal_path, "image")).pack(side="left", padx=(6, 0))
        reveal_out = ctk.CTkTextbox(reveal_tab, height=140, fg_color="#0a1119",
                                    border_width=1, border_color=BORDER)
        reveal_out.pack(fill="x", pady=8)

        def reveal():
            reveal_out.delete("1.0", "end")
            reveal_out.insert("1.0", stego.extract_text(reveal_path.get().strip()))
            self._award("Steganography", 15, "Extracted a hidden message")

        ctk.CTkButton(reveal_tab, text="Reveal message", fg_color=BLUE, font=(FONT, 12, "bold"),
                      command=reveal).pack(anchor="w")

        def pick(entry_widget, _kind):
            path = _read_file_dialog()
            if path:
                entry_widget.delete(0, "end")
                entry_widget.insert(0, path)

    def page_exif(self):
        page = self._page("EXIF Metadata",
                          "See what a photo says about you: camera model, timestamps and GPS coordinates.")
        body = self._card(page, "Photo")
        row = self._row(body)
        path = ctk.CTkEntry(row, height=34)
        path.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(row, text="Browse", width=80, fg_color=BORDER,
                      command=lambda: pick(path)).pack(side="left", padx=(6, 0))
        output = self._output(body, 280)

        def pick(entry_widget):
            chosen = _read_file_dialog()
            if chosen:
                entry_widget.delete(0, "end")
                entry_widget.insert(0, chosen)

        def extract():
            output.delete("1.0", "end")
            data = exif_tool.get_exif_data(path.get().strip())
            for key, value in data.items():
                output.insert("end", f"{key}: {value}\n")
            self._award("EXIF Metadata", 20, "Read image metadata")

        def strip():
            source = path.get().strip()
            if not source:
                return
            destination = os.path.splitext(source)[0] + "_clean" + os.path.splitext(source)[1]
            message = exif_tool.strip_exif(source, destination)
            output.delete("1.0", "end")
            output.insert("end", message)
            self._award("EXIF Metadata", 20, "Removed metadata from an image")

        buttons = self._row(body)
        ctk.CTkButton(buttons, text="Extract metadata", fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=extract).pack(side="left", padx=(0, 8))
        ctk.CTkButton(buttons, text="Strip & save copy", fg_color=BLUE, font=(FONT, 12, "bold"),
                      command=strip).pack(side="left")

    def page_integrity(self):
        page = self._page("File Integrity",
                          "Hash a file, verify it against a known value, and save a baseline to detect silent changes.")
        body = self._card(page, "File")
        row = self._row(body)
        path = ctk.CTkEntry(row, height=34)
        path.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(row, text="Browse", width=80, fg_color=BORDER,
                      command=lambda: pick(path)).pack(side="left", padx=(6, 0))
        expected = ctk.CTkEntry(body, placeholder_text="Expected SHA-256 / SHA-1 / MD5 (optional)", height=34)
        expected.pack(fill="x", pady=8)
        output = self._output(body, 240)

        def pick(entry_widget):
            chosen = _read_file_dialog()
            if chosen:
                entry_widget.delete(0, "end")
                entry_widget.insert(0, chosen)

        def show(data):
            output.delete("1.0", "end")
            if "error" in data:
                output.insert("end", data["error"])
                return
            output.insert("end", f"File:   {data['path']}\n")
            output.insert("end", f"Size:   {data['size']} bytes\n")
            output.insert("end", f"MD5:    {data['md5']}\n")
            output.insert("end", f"SHA-1:  {data['sha1']}\n")
            output.insert("end", f"SHA-256:{data['sha256']}\n")
            if "match" in data:
                text = "MATCH" if data["match"] else "DOES NOT MATCH"
                output.insert("end", f"\nVerification: {text} ({data['matched_algo'] or 'no algo'})\n")
            if "baseline" in data:
                output.insert("end", f"Baseline: {data['baseline']}\n")
            if "saved_at" in data:
                output.insert("end", f"Saved at: {data['saved_at']}\n")
            self._award("File Integrity", 20, "Hashed a file")

        def do_hash():
            self._task(lambda log: file_integrity.hash_file(path.get().strip()), show)

        def do_verify():
            self._task(lambda log: file_integrity.verify_file(path.get().strip(), expected.get()), show)

        def do_save():
            self._task(lambda log: file_integrity.save_baseline(path.get().strip()), show)

        def do_check():
            self._task(lambda log: file_integrity.check_baseline(path.get().strip()), show)

        buttons = ctk.CTkFrame(body, fg_color="transparent")
        buttons.pack(fill="x")
        for label, command, color in [
            ("Hash file", do_hash, ACCENT), ("Verify", do_verify, BLUE),
            ("Save baseline", do_save, "#1b2735"), ("Check baseline", do_check, "#1b2735"),
        ]:
            ctk.CTkButton(buttons, text=label, fg_color=color, height=32,
                          text_color="#04120c" if color == ACCENT else TEXT,
                          command=command).pack(side="left", padx=(0, 6))

    def page_shred(self):
        page = self._page("Secure File Shredder",
                          "Overwrite a file several times, then delete it. This cannot be undone.")
        body = self._card(page, "Confirmation")
        ctk.CTkLabel(body, text="Shredding is permanent. There is no recycle bin and no undo.",
                     text_color=DANGER, font=(FONT, 12, "bold"), anchor="w").pack(fill="x")
        row = self._row(body)
        path = ctk.CTkEntry(row, height=34)
        path.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(row, text="Browse", width=80, fg_color=BORDER,
                      command=lambda: pick(path)).pack(side="left", padx=(6, 0))
        pass_row = self._row(body)
        ctk.CTkLabel(pass_row, text="Passes", text_color=MUTED).pack(side="left")
        passes = ctk.CTkSlider(pass_row, from_=1, to=7, number_of_steps=6, width=220)
        passes.set(3)
        passes.pack(side="left", padx=10)
        confirm = ctk.CTkCheckBox(body, text="I understand this file will be gone forever")
        confirm.pack(anchor="w", pady=10)
        result = ctk.CTkLabel(body, text="", text_color=MUTED, anchor="w")
        result.pack(fill="x")

        def pick(entry_widget):
            chosen = _read_file_dialog()
            if chosen:
                entry_widget.delete(0, "end")
                entry_widget.insert(0, chosen)

        def run():
            if not confirm.get():
                result.configure(text="Tick the confirmation box first.", text_color=WARN)
                return
            value = path.get().strip()
            if not value:
                return
            self._task(lambda log: shredder.shred_file(value, int(passes.get())), done)

        def done(message):
            ok = str(message).startswith("Shredded")
            result.configure(text=message, text_color=ACCENT if ok else DANGER)
            if ok:
                self._award("File Shredder", 25, "Shredded a file")

        ctk.CTkButton(body, text="Shred file", fg_color=DANGER, font=(FONT, 12, "bold"),
                      command=lambda: run()).pack(anchor="w")

    # ------------------------------------------------------------------ attack lab
    def page_brute(self):
        page = self._page("Brute Force Demo",
                          "A safe, offline simulation. It shows why account lockouts and slow hashing matter.")
        body = self._card(page, "Target and defence")
        row = self._row(body)
        ctk.CTkLabel(row, text="Password", text_color=MUTED).pack(side="left")
        target = ctk.CTkEntry(row, width=170, height=34)
        target.insert(0, "secret123")
        target.pack(side="left", padx=(6, 14))
        ctk.CTkLabel(row, text="Max attempts", text_color=MUTED).pack(side="left")
        attempts = ctk.CTkEntry(row, width=70, height=34)
        attempts.insert(0, "6")
        attempts.pack(side="left", padx=(6, 14))
        ctk.CTkLabel(row, text="Delay", text_color=MUTED).pack(side="left")
        delay = ctk.CTkSlider(row, from_=0.05, to=1.0, number_of_steps=19, width=140)
        delay.set(0.2)
        delay.pack(side="left", padx=6)

        ctk.CTkLabel(body, text="Wordlist (one per line)", text_color=MUTED, anchor="w").pack(fill="x", pady=(8, 0))
        words = ctk.CTkTextbox(body, height=90, fg_color="#0a1119", border_width=1,
                               border_color=BORDER)
        words.insert("1.0", "123456\npassword\nadmin\nsecret123\nqwerty\nletmein")
        words.pack(fill="x")
        output = self._output(body, 240)

        def run():
            wordlist = [w.strip() for w in words.get("1.0", "end-1c").splitlines() if w.strip()]
            try:
                max_attempts = max(1, int(attempts.get().strip()))
            except ValueError:
                max_attempts = 6
            output.delete("1.0", "end")
            if not wordlist:
                output.insert("end", "Wordlist is empty.\n")
                return
            self._task(
                lambda log: brute_demo.run_simulation(wordlist_path=wordlist,
                                                      target_password=target.get(),
                                                      max_attempts=max_attempts,
                                                      delay=float(delay.get()),
                                                      log_callback=log),
                done,
                on_log=lambda message: (output.insert("end", message + "\n"), output.see("end")),
            )

        def done(result):
            if isinstance(result, dict) and result.get("success"):
                self._award("Brute Force Lab", 30, "Simulated a successful brute force")
            else:
                self._award("Brute Force Lab", 20, "Simulated a blocked brute force")

        ctk.CTkButton(body, text="Launch simulation", fg_color=DANGER, font=(FONT, 12, "bold"),
                      command=lambda: run()).pack(anchor="w", pady=(8, 0))

    def page_phish(self):
        page = self._page("Phishing Detector",
                          "Scores message text and URLs for common phishing patterns, then defangs the links.")
        body = self._card(page, "Suspicious message")
        message = ctk.CTkTextbox(body, height=150, fg_color="#0a1119", border_width=1,
                                 border_color=BORDER)
        message.pack(fill="x")
        verdict = ctk.CTkLabel(body, text="", font=(FONT, 20, "bold"), anchor="w")
        verdict.pack(fill="x", pady=6)
        output = self._output(body, 260)

        def load_sample():
            message.delete("1.0", "end")
            message.insert("1.0", "URGENT: Dear customer, your account is suspended. "
                                  "Verify your password now at http://paypa1-secure.tk/login "
                                  "or your payment will fail immediately!")

        def run():
            data = phishing_check.get_phishing_score(message.get("1.0", "end-1c"))
            colors = {"HIGH": DANGER, "MEDIUM": WARN, "LOW": ACCENT}
            verdict.configure(text=f"{data['risk_level']} RISK  ·  score {data['score']}",
                              text_color=colors.get(data["risk_level"], MUTED))
            output.delete("1.0", "end")
            if data["findings"]:
                for finding in data["findings"]:
                    output.insert("end", f"- {finding}\n")
            else:
                output.insert("end", "No obvious indicators.\n")
            if data["urls"]:
                output.insert("end", "\nDefanged links:\n")
                for item in data["urls"]:
                    output.insert("end", f"  {item['defanged']}\n")
            self._award("Phishing Detector", 20, f"Scored a message as {data['risk_level']}")

        buttons = self._row(body)
        ctk.CTkButton(buttons, text="Scan message", fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=lambda: run()).pack(side="left", padx=(0, 8))
        ctk.CTkButton(buttons, text="Load example", fg_color=BORDER,
                      command=load_sample).pack(side="left")

    def page_logs(self):
        page = self._page("Log Analyzer",
                          "Defensive analysis of auth logs: brute-force bursts and logins that follow them.")
        body = self._card(page, "Log input")
        text = ctk.CTkTextbox(body, height=190, font=(MONO, 10), fg_color="#0a1119",
                              border_width=1, border_color=BORDER)
        text.pack(fill="x")
        summary = ctk.CTkLabel(body, text="", font=(FONT, 12, "bold"), anchor="w")
        summary.pack(fill="x", pady=4)
        output = self._output(body, 220)

        def load_sample():
            text.delete("1.0", "end")
            text.insert("1.0", SAMPLE_LOG)

        def load_file():
            chosen = _read_file_dialog()
            if chosen:
                try:
                    with open(chosen, "r", encoding="utf-8", errors="replace") as handle:
                        text.delete("1.0", "end")
                        text.insert("1.0", handle.read())
                except Exception as exc:
                    self.set_status(f"Cannot read file: {exc}")

        def run():
            data = log_analyzer.analyze_logs(text.get("1.0", "end-1c"))
            summary.configure(text=f"{data['total_lines']} lines · {data['failed']} failed · "
                                   f"{data['success']} success", text_color=TEXT)
            output.delete("1.0", "end")
            if data["timeline"]:
                output.insert("end", "Failures per IP\n")
                for row in data["timeline"]:
                    output.insert("end", f"  {row['ip']:<18} {row['bar']} {row['count']}\n")
            if data["top_users"]:
                output.insert("end", "\nTop targeted users: " + ", ".join(f"{u}({c})" for u, c in data["top_users"][:5]))
            output.insert("end", "\n\nAlerts\n")
            for alert in data["alerts"]:
                output.insert("end", f"  ! {alert}\n")
            achievement = "defender" if any("brute force" in a.lower() for a in data["alerts"]) else None
            self._award("Log Analyzer", 25, "Analyzed an authentication log", achievement)

        buttons = self._row(body)
        for label, command, color in [
            ("Analyze", run, ACCENT), ("Load sample", load_sample, "#1b2735"),
            ("Open log file", load_file, "#1b2735"),
        ]:
            ctk.CTkButton(buttons, text=label, fg_color=color,
                          text_color="#04120c" if color == ACCENT else TEXT,
                          command=command).pack(side="left", padx=(0, 6))

    def page_sandbox(self):
        page = self._page("Keylogger Sandbox",
                          "Simulation only. It records what you type in this box and never leaves the app.")
        body = self._card(page, "Watch what a keylogger would capture")
        sandbox = key_sandbox.KeySandbox()
        entry = ctk.CTkEntry(body, placeholder_text="Type here and watch the log...", height=40)
        entry.pack(fill="x")
        log_box = ctk.CTkTextbox(body, height=200, font=(MONO, 11), fg_color="#0a1119",
                                 border_width=1, border_color=BORDER)
        log_box.pack(fill="x", pady=8)
        report = ctk.CTkLabel(body, text="", text_color=MUTED, anchor="w")
        report.pack(fill="x")

        def on_key(event):
            if event.char and event.char.isprintable():
                sandbox.log_key(event.char)
            elif event.keysym in ("Return", "Tab"):
                sandbox.log_key("\n" if event.keysym == "Return" else "\t")
            log_box.delete("1.0", "end")
            log_box.insert("1.0", sandbox.get_logs())

        entry.bind("<KeyRelease>", on_key)

        def show_report():
            data = sandbox.report()
            report.configure(text=f"{data['keystrokes']} keys in {data['seconds']}s "
                                  f"({data['rate']}/s). {data['note']}")
            self._award("Keylogger Sandbox", 15, "Observed simulated keystroke capture")

        def clear():
            sandbox.clear()
            log_box.delete("1.0", "end")
            report.configure(text="")

        ctk.CTkButton(body, text="Show analysis", fg_color=ACCENT, text_color="#04120c",
                      command=show_report).pack(side="left", padx=(0, 8))
        ctk.CTkButton(body, text="Clear", fg_color=BORDER, command=clear).pack(side="left")

    # ------------------------------------------------------------------ threat intel
    def page_email(self):
        page = self._page("Email Header Analyzer",
                          "Paste raw headers. The tool compares sender domains and reads SPF, DKIM and DMARC results.")
        body = self._card(page, "Raw headers")
        text = ctk.CTkTextbox(body, height=170, font=(MONO, 10), fg_color="#0a1119",
                              border_width=1, border_color=BORDER)
        text.pack(fill="x")
        verdict = ctk.CTkLabel(body, text="", font=(FONT, 18, "bold"), anchor="w")
        verdict.pack(fill="x", pady=4)
        output = self._output(body, 250)

        def load_sample():
            text.delete("1.0", "end")
            text.insert("1.0", SAMPLE_EMAIL)

        def run():
            data = email_header_analyzer.analyze_headers(text.get("1.0", "end-1c"))
            output.delete("1.0", "end")
            if "error" in data:
                verdict.configure(text=data["error"], text_color=DANGER)
                return
            colors = {"HIGH": DANGER, "MEDIUM": WARN, "LOW": ACCENT}
            verdict.configure(text=f"{data['risk']} RISK  ·  score {data['score']}",
                              text_color=colors.get(data["risk"], MUTED))
            output.insert("end", f"From domain:   {data['from_domain']}\n")
            output.insert("end", f"Received hops: {data['hops']}\n")
            output.insert("end", "Auth:          " + ", ".join(
                f"{key.upper()}={value}" for key, value in data["auth"].items()) + "\n\n")
            for finding in data["findings"]:
                output.insert("end", f"- {finding}\n")
            self._award("Email Headers", 25, f"Analyzed headers ({data['risk']} risk)")

        buttons = self._row(body)
        ctk.CTkButton(buttons, text="Analyze headers", fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=lambda: run()).pack(side="left", padx=(0, 8))
        ctk.CTkButton(buttons, text="Load example", fg_color=BORDER,
                      command=load_sample).pack(side="left")

    def page_ioc(self):
        page = self._page("IOC Extractor",
                          "Pull IPs, domains, URLs, hashes, emails and CVEs from any text. Copy or export a defanged list.")
        body = self._card(page, "Evidence text")
        text = ctk.CTkTextbox(body, height=140, font=(MONO, 10), fg_color="#0a1119",
                              border_width=1, border_color=BORDER)
        text.pack(fill="x")
        summary = ctk.CTkLabel(body, text="", font=(FONT, 11, "bold"), anchor="w")
        summary.pack(fill="x", pady=4)
        output = self._output(body, 250)
        last = {"data": None}

        def load_sample():
            text.delete("1.0", "end")
            text.insert("1.0", SAMPLE_IOC)

        def run():
            data = ioc_extractor.extract(text.get("1.0", "end-1c"))
            last["data"] = data
            summary.configure(text="  ·  ".join(f"{k}: {v}" for k, v in data["counts"].items()),
                              text_color=TEXT)
            output.delete("1.0", "end")
            for label, key in (("URLs", "urls"), ("Domains", "domains"), ("IPs", "ips"),
                               ("Emails", "emails"), ("Hashes", "hashes"), ("CVEs", "cves")):
                if data[key]:
                    output.insert("end", f"[{label}]\n")
                    for value in data[key]:
                        output.insert("end", f"  {ioc_extractor.defang(value)}\n")
            if data["private_ips"]:
                output.insert("end", "\nPrivate IPs: " + ", ".join(data["private_ips"]) + "\n")
            self._award("IOC Extractor", 20, "Extracted indicators from text")

        def export(kind):
            data = last["data"]
            if not data:
                self.set_status("Extract indicators first.")
                return
            extension = ".json" if kind == "json" else ".csv"
            path = filedialog.asksaveasfilename(
                title="Export indicators", defaultextension=extension,
                initialfile="iocs" + extension,
                filetypes=[(kind.upper(), "*" + extension)])
            if not path:
                return
            try:
                content = ioc_extractor.to_json(data) if kind == "json" else ioc_extractor.to_csv(data)
                with open(path, "w", encoding="utf-8") as handle:
                    handle.write(content)
                self.set_status(f"Saved {path}")
            except Exception as exc:
                self.set_status(f"Cannot save: {exc}")

        buttons = self._row(body)
        for label, command, color in [
            ("Extract", lambda: run(), ACCENT),
            ("Export JSON", lambda: export("json"), "#1b2735"),
            ("Export CSV", lambda: export("csv"), "#1b2735"),
            ("Load example", load_sample, "#1b2735"),
        ]:
            ctk.CTkButton(buttons, text=label, fg_color=color,
                          text_color="#04120c" if color == ACCENT else TEXT,
                          command=command).pack(side="left", padx=(0, 6))

    def page_inspector(self):
        page = self._page("File Inspector",
                          "Find the real file type, entropy and suspicious strings before you open an unknown file.")
        body = self._card(page, "File")
        row = self._row(body)
        path = ctk.CTkEntry(row, height=34)
        path.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(row, text="Browse", width=80, fg_color=BORDER,
                      command=lambda: pick(path)).pack(side="left", padx=(6, 0))
        verdict = ctk.CTkLabel(body, text="", font=(FONT, 16, "bold"), anchor="w")
        verdict.pack(fill="x", pady=4)
        meter = ctk.CTkProgressBar(body, height=10, progress_color=ACCENT, fg_color="#1b2735")
        meter.pack(fill="x", pady=2)
        meter.set(0)
        output = self._output(body, 220)

        def pick(entry_widget):
            chosen = _read_file_dialog()
            if chosen:
                entry_widget.delete(0, "end")
                entry_widget.insert(0, chosen)

        def run():
            data = file_inspector.inspect_file(path.get().strip())
            output.delete("1.0", "end")
            if "error" in data:
                verdict.configure(text=data["error"], text_color=DANGER)
                return
            verdict.configure(text=f"{data['type']}  ·  entropy {data['entropy']}/8",
                              text_color=TEXT)
            meter.set(min(1.0, data["entropy"] / 8))
            output.insert("end", f"Path:      {data['path']}\n")
            output.insert("end", f"Size:      {data['size']} bytes\n")
            output.insert("end", f"Extension: {data['extension']}\n")
            output.insert("end", f"Type:      {data['type']}\n")
            output.insert("end", f"Entropy:   {data['entropy']} bits/byte\n")
            output.insert("end", f"Verdict:   {data['verdict']}\n")
            output.insert("end", f"Strings:   {data['strings']}\n")
            if data["longest"]:
                output.insert("end", f"Longest:   {data['longest']}\n")
            if data["markers"]:
                output.insert("end", "\nSuspicious strings:\n"
                              + "\n".join("  - " + item for item in data["markers"]))
            if data["masked"]:
                output.insert("end", "\nWARNING: the extension does not match the real file type.\n")
            self._award("File Inspector", 20, f"Inspected {data['type']}")

        ctk.CTkButton(body, text="Inspect file", fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=lambda: run()).pack(anchor="w", pady=(6, 0))

    def page_subdomains(self):
        page = self._page("Subdomain Scanner",
                          "Checks common names against DNS to find forgotten portals. Use it only on domains you own.")
        body = self._card(page, "Domain")
        row = self._row(body)
        domain = ctk.CTkEntry(row, placeholder_text="example.com", height=36)
        domain.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(row, text="Scan", width=90, fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=lambda: run()).pack(side="left", padx=(6, 0))
        word_row = self._row(body)
        ctk.CTkLabel(word_row, text="Wordlist", text_color=MUTED).pack(side="left")
        wordlist = ctk.CTkEntry(word_row, height=30)
        wordlist.insert(0, subdomain_enum.default_wordlist())
        wordlist.pack(side="left", fill="x", expand=True, padx=6)
        ctk.CTkButton(word_row, text="Browse", width=80, fg_color=BORDER,
                      command=lambda: pick(wordlist)).pack(side="left")
        output = self._output(body, 280)

        def pick(entry_widget):
            chosen = _read_file_dialog()
            if chosen:
                entry_widget.delete(0, "end")
                entry_widget.insert(0, chosen)

        def run():
            value = domain.get().strip()
            if not value:
                return
            output.delete("1.0", "end")
            self.set_status(f"Scanning subdomains of {value}...")
            self._task(
                lambda log: subdomain_enum.scan(value, wordlist.get().strip(), log_callback=log),
                done,
                on_log=lambda message: (output.insert("end", message + "\n"), output.see("end")),
            )

        def done(data):
            if isinstance(data, dict) and "error" in data:
                output.insert("end", data["error"] + "\n")
                return
            output.insert("end", f"\nFound {len(data['found'])} live name(s).\n")
            for row_data in data["found"]:
                output.insert("end", f"  {row_data['host']:<34} {', '.join(row_data['ips'])}\n")
            achievement = "researcher" if data["found"] else None
            self._award("Subdomain Scanner", 30, f"Checked {data['checked']} names", achievement)

        domain.bind("<Return>", lambda event: run())

    def page_breach(self):
        page = self._page("Breach Check",
                          "Checks a password against known breach data. Only 5 characters of the hash leave this computer.")
        body = self._card(page, "Password")
        entry = ctk.CTkEntry(body, placeholder_text="Password to check", height=38, show="•")
        entry.pack(fill="x")
        result = ctk.CTkLabel(body, text="", font=(FONT, 20, "bold"), anchor="w")
        result.pack(fill="x", pady=8)
        detail = self._output(body, 120)

        def run():
            value = entry.get()
            if not value:
                return
            result.configure(text="Checking...", text_color=MUTED)
            self._task(lambda log: breach_check.check_password(value), done)

        def done(data):
            detail.delete("1.0", "end")
            if "error" in data:
                result.configure(text="Check failed.", text_color=DANGER)
                detail.insert("end", data["error"])
                return
            if data["breached"]:
                result.configure(text=f"FOUND {data['count']:,} times in breaches", text_color=DANGER)
                detail.insert("end", "Change this password everywhere and turn on MFA.\n")
            else:
                result.configure(text="Not found in known breaches", text_color=ACCENT)
            detail.insert("end", data["note"] + "\n")
            self._award("Breach Check", 20, "Checked a password against breach data")

        entry.bind("<Return>", lambda event: run())
        ctk.CTkButton(body, text="Check password", fg_color=ACCENT, text_color="#04120c",
                      font=(FONT, 12, "bold"), command=lambda: run()).pack(anchor="w")

    def page_hardening(self):
        page = self._page("Hardening Checklist",
                          "Practical steps that protect real people. Tick items as you do them. Progress is saved here.")
        state = profile.checklist_state()
        total = profile.summary()["checklist_total"]

        progress_card = self._card(page)
        ctk.CTkLabel(progress_card, text="Your progress", font=(FONT, 12, "bold"),
                     text_color=TEXT, anchor="w").pack(fill="x")
        progress_label = ctk.CTkLabel(progress_card, text="", font=(FONT, 11),
                                      text_color=MUTED, anchor="w")
        progress_label.pack(fill="x", pady=(2, 4))
        bar = ctk.CTkProgressBar(progress_card, height=10, progress_color=ACCENT, fg_color="#1b2735")
        bar.pack(fill="x")

        def refresh_progress():
            count = len(profile.checklist_state())
            bar.set(count / max(total, 1))
            progress_label.configure(text=f"{count} of {total} items complete")
            return count

        def toggle(key, checkbox):
            count = profile.toggle_checklist(key, bool(checkbox.get()))
            refresh_progress()
            if count == total and profile.award_achievement("sentinel"):
                self._award("Hardening Checklist", 50, "Every hardening item complete")
                self._toast("Sentinel", "Complete hardening checklist")
            else:
                self.set_status(f"Checklist saved ({count}/{total})")

        refresh_progress()

        for category, items in hardening.CHECKLIST:
            body = self._card(page, category)
            for key, title, how in items:
                checkbox = ctk.CTkCheckBox(body, text=title, font=(FONT, 12), checkbox_width=20,
                                           checkbox_height=20, border_color=BORDER,
                                           fg_color=ACCENT, hover_color="#00b377")
                if key in state:
                    checkbox.select()
                checkbox.pack(anchor="w", pady=(4, 0))
                checkbox.configure(command=lambda c=checkbox, k=key: toggle(k, c))
                ctk.CTkLabel(body, text=how, font=(FONT, 10), text_color=MUTED,
                             anchor="w", wraplength=760, justify="left").pack(fill="x", padx=(28, 0))

    # ------------------------------------------------------------------ academy
    def page_quiz(self):
        page = self._page("Security Academy",
                          "Twelve questions on the ideas behind the tools. Perfect score = Scholar achievement.")
        state = {"index": 0, "score": 0, "answered": False, "awarded": False}
        header = ctk.CTkLabel(page, text="", font=(FONT, 12, "bold"), text_color=MUTED, anchor="w")
        header.pack(fill="x", pady=(0, 4))
        area = ctk.CTkFrame(page, fg_color="transparent")
        area.pack(fill="x")

        def render_question():
            for child in area.winfo_children():
                child.destroy()
            total = len(cyber_quiz.QUESTIONS)
            question = cyber_quiz.QUESTIONS[state["index"]]
            header.configure(text=f"Question {state['index'] + 1} of {total}   ·   "
                                  f"Score {state['score']}/{state['index']}")
            state["answered"] = False
            ctk.CTkLabel(area, text=question["q"], font=(FONT, 18, "bold"), text_color=TEXT,
                         anchor="w", wraplength=780, justify="left").pack(fill="x", pady=(6, 10))
            feedback = ctk.CTkLabel(area, text="", font=(FONT, 11), text_color=MUTED,
                                    anchor="w", wraplength=780, justify="left")
            buttons = []

            def choose(index, feedback=feedback, buttons=buttons):
                if state["answered"]:
                    return
                state["answered"] = True
                correct = index == question["answer"]
                if correct:
                    state["score"] += 1
                    feedback.configure(text="Correct. " + question["why"], text_color=ACCENT)
                else:
                    feedback.configure(text="Not quite. " + question["why"], text_color=DANGER)
                for button in buttons:
                    button.configure(state="disabled")
                ctk.CTkButton(area, text="Next question →", fg_color=BLUE, width=160,
                              command=advance).pack(anchor="w", pady=(8, 0))

            for index, option in enumerate(question["options"]):
                button = ctk.CTkButton(area, text=f"{chr(65 + index)}.  {option}", anchor="w",
                                       fg_color="#131d29", hover_color="#1b2735", height=36,
                                       command=lambda i=index: choose(i))
                button.pack(fill="x", pady=2)
                buttons.append(button)
            feedback.pack(fill="x", pady=6)

        def advance():
            state["index"] += 1
            if state["index"] >= len(cyber_quiz.QUESTIONS):
                finish()
            else:
                render_question()

        def finish():
            for child in area.winfo_children():
                child.destroy()
            total = len(cyber_quiz.QUESTIONS)
            grade = cyber_quiz.grade(state["score"], total)
            header.configure(text="Quiz complete")
            ctk.CTkLabel(area, text=f"{state['score']} / {total}", font=(FONT, 40, "bold"),
                         text_color=ACCENT).pack(pady=(10, 0))
            ctk.CTkLabel(area, text=f"Grade {grade}", font=(FONT, 18, "bold"),
                         text_color=TEXT).pack()
            if not state["awarded"]:
                state["awarded"] = True
                achievement = "scholar" if state["score"] == total else None
                self._award("Academy Quiz", 10 + state["score"] * 5,
                            f"Quiz score {state['score']}/{total}", achievement)
            ctk.CTkButton(area, text="Try again", fg_color=BLUE,
                          command=lambda: (state.update({"index": 0, "score": 0}),
                                           render_question())).pack(pady=12)

        render_question()

    def page_about(self):
        page = self._page("About Cyber Lab PRO",
                          f"Version {VERSION}. A local-first security toolkit for learning and for testing systems you own.")
        body = self._card(page, "Why this exists")
        ctk.CTkLabel(body, text="Most learners meet security as slides. This lab instead lets you run a real "
                               "header check, look at a real certificate, hide real data in a pixel, and see a "
                               "brute-force attempt fail against a lockout. Every module explains the defence.",
                     font=(FONT, 12), text_color=MUTED, wraplength=780, justify="left",
                     anchor="w").pack(fill="x")

        privacy = self._card(page, "Privacy")
        ctk.CTkLabel(privacy, text="XP and achievements live in ~/.cyber_lab_pro on this machine. "
                                   "Nothing is uploaded. Network modules contact only the host you type in.",
                     font=(FONT, 12), text_color=MUTED, wraplength=780, justify="left",
                     anchor="w").pack(fill="x")

        ethics = self._card(page, "Ethics and the law")
        ctk.CTkLabel(ethics, text="Use these tools only on systems you own or have written permission to test. "
                                  "Unauthorised scanning and access are illegal in most countries.",
                     font=(FONT, 12), text_color=WARN, wraplength=780, justify="left",
                     anchor="w").pack(fill="x")

        reset = self._card(page, "Profile")
        ctk.CTkLabel(reset, text=f"Profile file: {profile.PROFILE_PATH}", font=(MONO, 10),
                     text_color=MUTED, anchor="w").pack(fill="x")
        ctk.CTkButton(reset, text="Reset all progress", fg_color=DANGER, width=170,
                      command=lambda: reset_profile()).pack(anchor="w", pady=(8, 0))

        def reset_profile():
            profile.save(profile._blank())
            self._refresh_header()
            self.set_status("Profile reset. XP and achievements cleared.")


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("green")
    App().mainloop()
