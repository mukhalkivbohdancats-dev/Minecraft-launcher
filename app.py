import base64, os, sys, urllib.request, webbrowser, webview

class Api:
    def get(self, url):
        req = urllib.request.Request(url, headers={"User-Agent": "KishkaLauncher/1.0"})
        return urllib.request.urlopen(req, timeout=30).read().decode("utf-8-sig")
    def open(self, url):
        if url.startswith(("http://", "https://")):
            webbrowser.open(url)
    def play(self):
        os.startfile("minecraft://")
    def save(self, data):
        folder = os.path.join(os.path.expanduser("~"), "Downloads")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "kishka_skin.png")
        with open(path, "wb") as f:
            f.write(base64.b64decode(data))
        return path

base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
webview.create_window("Kishka Launcher", os.path.join(base, "ui", "index.html"), js_api=Api(), width=1100, height=720)
webview.start(private_mode=False)
