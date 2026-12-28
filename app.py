import os, sys, urllib.request, webbrowser, webview

class Api:
    def get(self, url):
        req = urllib.request.Request(url, headers={"User-Agent": "KishkaLauncher/1.0"})
        return urllib.request.urlopen(req, timeout=30).read().decode("utf-8-sig")
    def open(self, url):
        if url.startswith(("http://", "https://")):
            webbrowser.open(url)
    def play(self):
        os.startfile("minecraft://")

base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
webview.create_window("Kishka Launcher", os.path.join(base, "ui", "index.html"), js_api=Api(), width=1000, height=650)
webview.start(private_mode=False)
