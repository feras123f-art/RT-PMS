"""Run RT-PMS as a private, loopback-only browser application."""

from __future__ import annotations

import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser

HOST = "127.0.0.1"
PORT = 8501
URL = f"http://{HOST}:{PORT}"
HEALTH_URL = f"{URL}/_stcore/health"


def wait_until_ready(process: subprocess.Popen[bytes], timeout: int = 60) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            return False
        try:
            with urllib.request.urlopen(HEALTH_URL, timeout=2) as response:
                if response.status == 200:
                    return True
        except (urllib.error.URLError, TimeoutError, OSError):
            time.sleep(1)
    return False


def main() -> int:
    command = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "app.py",
        "--server.address",
        HOST,
        "--server.port",
        str(PORT),
        "--server.headless",
        "true",
        "--server.enableCORS",
        "true",
        "--browser.gatherUsageStats",
        "false",
    ]
    print("Starting RT-PMS locally. Network access is restricted to this computer.")
    process = subprocess.Popen(command)
    try:
        if not wait_until_ready(process):
            print("RT-PMS could not start. Check the error messages above.")
            return process.returncode or 1
        print(f"RT-PMS is ready: {URL}")
        webbrowser.open(URL)
        print("Keep this window open while using RT-PMS. Press Ctrl+C to stop.")
        return process.wait()
    except KeyboardInterrupt:
        print("\nStopping RT-PMS...")
        return 0
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


if __name__ == "__main__":
    raise SystemExit(main())
