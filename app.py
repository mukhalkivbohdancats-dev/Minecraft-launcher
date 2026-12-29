import base64, json, os, re, subprocess, sys, time, urllib.request, webbrowser, webview
import minecraft_launcher_lib as mll
import net

SERVER = "wss://minecraft-launcher-25e2.onrender.com"
CLIENT_ID = "4e74a5c7-1e22-48e8-94b2-03cafe4dc875"  # впишіть Application (client) ID, схвалений Mojang
REDIRECT = "https://login.microsoftonline.com/common/oauth2/nativeclient"
GAME = os.path.join(os.path.expanduser("~"), ".kishka")

class Api:
    _window = _account = None
    _busy = False
    _args, _host, _listener = [], None, None
    def players(self):
        try:
            return net.players(SERVER) if SERVER else []
        except Exception:
            return []
    def host(self, nick, public, version):
        if not SERVER:
            return "Впишіть SERVER в app.py"
        try:
            with open(os.path.join(GAME, "logs", "latest.log"), errors="ignore") as f:
                ports = re.findall(r"(?:Started serving on|hosted on port)\D*(\d+)", f.read())
            if not ports:
                return "Спершу в грі відкрийте світ для локальної мережі"
            if self._host:
                self._host.close()
            self._host = net.Host(SERVER, int(ports[-1]), nick, version, public)
            return "Код кімнати: " + self._host.code
        except Exception as e:
            return f"Помилка: {e}"
    def join(self, code, version):
        if not SERVER or not version:
            return "Потрібні SERVER в app.py і вибрана версія Java"
        if self._listener:
            self._listener.close()
        self._listener, port = net.join(SERVER, code.strip())
        self._args = ["--server", "127.0.0.1", "--port", str(port), "--quickPlayMultiplayer", f"127.0.0.1:{port}"]
        try:
            return self.play_java(version)
        finally:
            self._args = []
    def get(self, url):
        req = urllib.request.Request(url, headers={"User-Agent": "KishkaLauncher/1.0"})
        return urllib.request.urlopen(req, timeout=30).read().decode("utf-8-sig")
    def open(self, url):
        if url.startswith("minecraft://?addExternalServer="):
            os.startfile(url)
        elif url.startswith(("http://", "https://")):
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
                subprocess.Popen(command + self._args, cwd=GAME, stdin=subprocess.DEVNULL, stdout=log, stderr=log, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            return "Minecraft запускається"
        except Exception as e:
            return f"Помилка: {type(e).__name__} {e}"
        finally:
            self._busy = False

base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
api = Api()
api._window = webview.create_window("Kishka Launcher", os.path.join(base, "ui", "index.html"), js_api=api, width=1100, height=720)
webview.start(private_mode=False)
