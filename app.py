import base64, json, os, subprocess, sys, time, urllib.request, webbrowser, webview
import minecraft_launcher_lib as mll

CLIENT_ID = ""  # впишіть Application (client) ID, схвалений Mojang
REDIRECT = "https://login.microsoftonline.com/common/oauth2/nativeclient"
GAME = os.path.join(os.path.expanduser("~"), ".kishka")

class Api:
    _window = _account = None
    _busy = False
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
    def _say(self, text):
        self._window.evaluate_js(f"toast({json.dumps(text)})")
    def _login(self):
        url, state, verifier = mll.microsoft_account.get_secure_login_data(CLIENT_ID, REDIRECT)
        win = webview.create_window("Microsoft", url, width=500, height=650)
        current = ""
        while not current.startswith(REDIRECT):
            time.sleep(0.5)
            if win not in webview.windows:
                raise RuntimeError("Вхід скасовано")
            current = win.get_current_url() or ""
        win.destroy()
        code = mll.microsoft_account.parse_auth_code_url(current, state)
        return mll.microsoft_account.complete_login(CLIENT_ID, None, REDIRECT, code, verifier)
    def play_java(self, version):
        if not CLIENT_ID:
            return "Спершу впишіть CLIENT_ID в app.py"
        if self._busy:
            return "Гра вже готується"
        self._busy = True
        try:
            if not self._account:
                account = self._login()
                if "name" not in account:
                    return "На цьому акаунті немає Minecraft Java"
                self._account = account
            info = {"max": 0, "time": 0}
            def progress(n):
                if time.time() - info["time"] > 1:
                    info["time"] = time.time()
                    self._say(f"Завантаження {n} / {info['max']}")
            mll.install.install_minecraft_version(version, GAME, callback={"setProgress": progress, "setMax": lambda n: info.update(max=n)})
            a = self._account
            command = mll.command.get_minecraft_command(version, GAME, {"username": a["name"], "uuid": a["id"], "token": a["access_token"]})
            with open(os.path.join(GAME, "kishka.log"), "w") as log:
                subprocess.Popen(command, cwd=GAME, stdin=subprocess.DEVNULL, stdout=log, stderr=log, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            return "Minecraft запускається"
        except Exception as e:
            return f"Помилка: {type(e).__name__} {e}"
        finally:
            self._busy = False

base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
api = Api()
api._window = webview.create_window("Kishka Launcher", os.path.join(base, "ui", "index.html"), js_api=api, width=1100, height=720)
webview.start(private_mode=False)
