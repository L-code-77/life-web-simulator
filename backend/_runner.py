# -*- coding: utf-8 -*-
"""Launcher for the packaged (PyInstaller) build of 人生模拟器.

Responsibilities:
  * resolve the bundled resources directory (``sys._MEIPASS``)
  * keep the SQLite database in a *persistent* location, because the
    PyInstaller temp directory is deleted when the process exits
  * start the Flask server, wait until the socket is really listening,
    then open the default browser
  * never die silently: failures are written to a log next to the exe and
    shown in a message box
"""
import os
import socket
import sys
import threading
import time
import traceback
import webbrowser

FROZEN = getattr(sys, "frozen", False)

if FROZEN:
    BASE = sys._MEIPASS
    EXE_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    BASE = os.path.dirname(os.path.abspath(__file__))
    EXE_DIR = BASE


def _writable_dir():
    for candidate in (EXE_DIR, os.path.join(os.environ.get("LOCALAPPDATA", EXE_DIR), "LifeSimulator")):
        try:
            os.makedirs(candidate, exist_ok=True)
            probe = os.path.join(candidate, ".write_probe")
            with open(probe, "w", encoding="utf-8") as fh:
                fh.write("ok")
            os.remove(probe)
            return candidate
        except OSError:
            continue
    return BASE


DATA_DIR = _writable_dir()
os.environ["DB_DIR"] = DATA_DIR
os.environ.setdefault("DB_NAME", "life_simulator.db")

if FROZEN:
    FRONTEND = os.path.join(BASE, "frontend", "dist")
else:
    FRONTEND = os.path.join(BASE, os.pardir, "frontend", "dist")
os.environ["FRONTEND_DIST"] = FRONTEND

HOST = "127.0.0.1"
PORT = 3001
URL = "http://localhost:%d" % PORT

LOG_PATH = os.path.join(EXE_DIR, "启动日志.txt")


def log(message):
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as fh:
            fh.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), message))
    except OSError:
        pass


def notify(title, text):
    """Best-effort native message box (works without tkinter)."""
    try:
        import ctypes

        ctypes.windll.user32.MessageBoxW(None, text, title, 0x40)
    except Exception:
        pass


def port_is_open(host, port, timeout=0.4):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def open_browser_when_ready():
    # Wait for the socket instead of a fixed sleep: on slower machines the
    # server may need more than the old hard-coded 2 seconds.
    for _ in range(120):
        if port_is_open(HOST, PORT):
            webbrowser.open(URL)
            return
        time.sleep(0.5)
    log("server did not start listening within 60s; opening browser anyway")
    webbrowser.open(URL)


def main():
    if port_is_open(HOST, PORT):
        # A previous instance is still running - just show it again.
        log("port %d already in use, opening browser only" % PORT)
        webbrowser.open(URL)
        return

    os.chdir(BASE)
    sys.path.insert(0, BASE)

    log("start: BASE=%s DATA_DIR=%s" % (BASE, DATA_DIR))

    from app import app

    log("frontend dist=%s exists=%s" % (FRONTEND, os.path.isdir(FRONTEND)))

    threading.Thread(target=open_browser_when_ready, daemon=True).start()
    from waitress import serve

    log("serving with waitress threads=8")
    serve(app, host=HOST, port=PORT, threads=8, channel_timeout=30)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        detail = traceback.format_exc()
        log(detail)
        notify("人生模拟器 启动失败", "程序启动失败，详细信息见：\n" + LOG_PATH + "\n\n" + detail[-600:])
        sys.exit(1)
