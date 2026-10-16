import sys, os, webbrowser, threading, time

# PyInstaller bundled mode
if hasattr(sys, "_MEIPASS"):
    BASE = sys._MEIPASS
    os.chdir(BASE)
else:
    BASE = os.path.dirname(os.path.abspath(__file__))

os.environ["DB_DIR"] = BASE

# Set frontend dist path for PyInstaller
if hasattr(sys, "_MEIPASS"):
    os.environ["FRONTEND_DIST"] = os.path.join(BASE, "frontend", "dist")

# Import and run app
sys.path.insert(0, BASE)
from app import app

def open_browser():
    time.sleep(2)
    webbrowser.open("http://localhost:3001")

threading.Thread(target=open_browser, daemon=True).start()
app.run(host="127.0.0.1", port=3001, debug=False)