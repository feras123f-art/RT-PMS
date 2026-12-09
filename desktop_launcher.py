"""Windows desktop launcher for the RT-PMS local Streamlit application."""

from __future__ import annotations

import os
import socket
import sys
import threading
import time
import webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

HOST = "127.0.0.1"
PORT = 8765


def application_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS"))
    return Path(__file__).resolve().parent


def user_data_dir() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA", Path.home()))
    folder = base / "RT-PMS"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def start_server(status_callback) -> None:
    root = application_root()
    os.environ["RT_PMS_DATA_DIR"] = str(user_data_dir())
    os.environ["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
    os.environ["STREAMLIT_SERVER_HEADLESS"] = "true"
    os.environ["STREAMLIT_SERVER_ADDRESS"] = HOST
    os.environ["STREAMLIT_SERVER_PORT"] = str(PORT)

    app_file = root / "app.py"
    if not app_file.exists():
        status_callback("تعذر العثور على ملفات التطبيق.")
        return

    def serve() -> None:
        try:
            from streamlit.web import cli as stcli

            sys.argv = [
                "streamlit", "run", str(app_file),
                "--server.address", HOST,
                "--server.port", str(PORT),
                "--server.headless", "true",
                "--browser.gatherUsageStats", "false",
                "--global.developmentMode", "false",
            ]
            stcli.main()
        except SystemExit:
            pass
        except Exception as exc:
            status_callback(f"حدث خطأ أثناء التشغيل: {exc}")

    threading.Thread(target=serve, daemon=True, name="RT-PMS-Server").start()

    for _ in range(90):
        with socket.socket() as sock:
            sock.settimeout(0.5)
            if sock.connect_ex((HOST, PORT)) == 0:
                status_callback("التطبيق يعمل. يمكنك فتح لوحة المراقبة.")
                return
        time.sleep(1)

    status_callback("لم يستجب الخادم خلال المهلة. أغلق البرنامج وحاول مجدداً.")


def main() -> None:
    window = tk.Tk()
    window.title("RT-PMS | نظام مراقبة المرضى")
    window.geometry("470x270")
    window.resizable(False, False)
    window.configure(padx=22, pady=18)

    tk.Label(window, text="RT-PMS", font=("Segoe UI", 22, "bold")).pack(pady=(4, 2))
    tk.Label(
        window,
        text="نظام مراقبة تعليمي ببيانات اصطناعية",
        font=("Segoe UI", 10),
    ).pack(pady=(0, 14))

    status = tk.StringVar(value="جارٍ تشغيل خادم التطبيق...")
    tk.Label(
        window, textvariable=status, font=("Segoe UI", 10),
        wraplength=410, justify="center",
    ).pack(pady=8)

    def update_status(message: str) -> None:
        window.after(0, lambda: status.set(message))

    def open_dashboard() -> None:
        webbrowser.open(f"http://{HOST}:{PORT}")

    buttons = tk.Frame(window)
    buttons.pack(pady=12)
    tk.Button(
        buttons, text="فتح لوحة المراقبة", command=open_dashboard,
        font=("Segoe UI", 10), width=18, state="normal",
    ).pack(side="left", padx=5)
    tk.Button(
        buttons, text="إغلاق البرنامج", command=window.destroy,
        font=("Segoe UI", 10), width=15,
    ).pack(side="left", padx=5)

    tk.Label(
        window,
        text="تنبيه: محاكاة أكاديمية فقط، وليست جهازاً طبياً.",
        font=("Segoe UI", 8),
    ).pack(side="bottom", pady=(8, 0))

    threading.Thread(
        target=start_server, args=(update_status,), daemon=True,
    ).start()

    def close_app() -> None:
        if messagebox.askyesno("إغلاق RT-PMS", "هل تريد إغلاق التطبيق؟"):
            os._exit(0)

    window.protocol("WM_DELETE_WINDOW", close_app)
    window.mainloop()


if __name__ == "__main__":
    main()
