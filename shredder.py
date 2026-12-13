"""Multi-pass file shredder."""

import os
import time


def shred_file(path, passes=3, log_callback=None):
    log = log_callback or (lambda msg: None)
    path = os.path.abspath(path or "")
    if not os.path.isfile(path):
        return "Error: not a file."

    size = os.path.getsize(path)
    passes = max(1, min(int(passes), 7))
    log(f"[*] Shredding {path} ({size} bytes, {passes} passes)")
    start = time.time()

    try:
        with open(path, "ba+", buffering=0) as handle:
            for number in range(1, passes + 1):
                handle.seek(0)
                handle.write(os.urandom(size))
                os.fsync(handle.fileno())
                log(f"[*] Pass {number}/{passes} complete")
        os.remove(path)
    except Exception as exc:
        return f"Error: {exc}"

    elapsed = time.time() - start
    return f"Shredded {os.path.basename(path)} with {passes} passes in {elapsed:.2f}s."
