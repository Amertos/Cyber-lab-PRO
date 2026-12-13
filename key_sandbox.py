"""Keylogger sandbox simulation. It only records keys typed inside the demo box."""

import time


class KeySandbox:
    def __init__(self):
        self.logs = []
        self.started = time.time()

    def log_key(self, char):
        if char in ("\r", "\n"):
            char = "⏎"
        elif char == "\t":
            char = "⇥"
        elif char == " ":
            char = "␣"
        self.logs.append(f"[{time.strftime('%H:%M:%S')}] {char}")
        return char

    def get_logs(self):
        return "\n".join(self.logs[-20:])

    def clear(self):
        self.logs = []
        self.started = time.time()

    def report(self):
        count = len(self.logs)
        elapsed = max(time.time() - self.started, 0.1)
        return {
            "keystrokes": count,
            "seconds": round(elapsed, 1),
            "rate": round(count / elapsed, 1),
            "note": ("A real keylogger would send this buffer to an attacker. "
                     "This sandbox keeps it in memory only and never leaves the app."),
        }
