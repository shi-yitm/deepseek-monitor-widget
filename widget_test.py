"""DeepSeek Monitor — pywebview widget (clean)"""
import os, json
DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(DIR, "balance.json")
W, H = 366, 562

# ── Read HTML ──
with open(os.path.join(DIR, "widget.html"), "r", encoding="utf-8") as f:
    html = f.read()

# ── Force winforms ──
from webview.guilib import initialize
initialize()

import webview

class Api:
    def __init__(self):
        self._window = None
    
    def get_data(self):
        """Return balance.json as string"""
        try:
            if os.path.exists(JSON_PATH):
                with open(JSON_PATH, "r", encoding="utf-8") as f:
                    return f.read()
        except:
            pass
        return '{"error":"no data"}'
    
    def minimize(self):
        if self._window:
            self._window.minimize()
    
    def close_window(self):
        if self._window:
            self._window.destroy()

api = Api()

window = webview.create_window(
    "DeepSeek Monitor",
    html=html,
    js_api=api,
    width=W, height=H,
    frameless=True,
    on_top=True,
    easy_drag=True,
    background_color="#0d1117",
    x=200, y=100,
)
api._window = window

print("Starting DeepSeek Monitor...")
webview.start(
    gui="winforms",
    debug=False,
    http_server=True,
    http_port=19998,
)
