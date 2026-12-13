"""Educational brute-force simulation. It never touches a real login form."""

import argparse
import time


def attempt_login(guess, attempt_count, target_password, delay=0.5, log_callback=None):
    log = log_callback or print
    log(f"[{attempt_count}] Trying: '{guess}'")
    if delay > 0:
        time.sleep(delay)
    return guess == target_password


def run_simulation(wordlist_path=None, single_guess=None, target_password="secret123",
                   max_attempts=5, delay=0.5, log_callback=None):
    log = log_callback or print
    log("[*] Brute Force Simulation (safe, offline demo)")
    log("[*] Target account: admin")
    log(f"[*] Target password (demo): {target_password}")
    log(f"[*] Defence: lockout after {max_attempts} attempts\n")

    attempts = 0
    if single_guess is not None:
        attempts = 1
        if attempt_login(single_guess, attempts, target_password, delay, log):
            log("\n[SUCCESS] Password cracked. Access granted.")
            return {"success": True, "attempts": attempts}
        log("\n[FAILED] Incorrect password.")
        return {"success": False, "attempts": attempts}

    try:
        if isinstance(wordlist_path, list):
            words = wordlist_path
        else:
            with open(wordlist_path, "r", encoding="latin-1") as handle:
                words = handle.readlines()
    except Exception as exc:
        log(f"Error: {exc}")
        return {"success": False, "attempts": 0}

    start = time.time()
    for line in words:
        if attempts >= max_attempts:
            log("\n[!!!] ACCOUNT LOCKED - rate limiting is active.")
            log("This is why lockouts and slow hashing stop brute force.")
            return {"success": False, "attempts": attempts, "locked": True}
        guess = line.strip()
        if not guess:
            continue
        attempts += 1
        if attempt_login(guess, attempts, target_password, delay, log):
            log(f"\n[SUCCESS] Password found: '{guess}' after {attempts} attempts.")
            return {"success": True, "attempts": attempts,
                    "elapsed": round(time.time() - start, 2)}
    log("\n[FAILED] Password not in the wordlist.")
    return {"success": False, "attempts": attempts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Brute-force simulator")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-w", "--wordlist")
    group.add_argument("-g", "--guess")
    parser.add_argument("-t", "--target", default="secret123")
    parser.add_argument("-m", "--max", type=int, default=5)
    args = parser.parse_args()
    run_simulation(args.wordlist, args.guess, args.target, args.max)
