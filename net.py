import json, socket, threading, urllib.request
from urllib.parse import quote, urlencode
from websockets.sync.client import connect

def start(target, *args):
    threading.Thread(target=target, args=args, daemon=True).start()

def pump(sock, ws):
    def upload():
        try:
            while data := sock.recv(65536):
                ws.send(data)
        except Exception:
            pass
        ws.close()
    start(upload)
    try:
        for message in ws:
            sock.sendall(message)
    except Exception:
        pass
    try:
        sock.shutdown(socket.SHUT_RDWR)
    except OSError:
        pass
    sock.close()

def players(server):
    url = server.replace("ws", "http", 1) + "/players"
    return json.load(urllib.request.urlopen(url, timeout=90))

class Host:
    def __init__(self, server, port, nick, version, public):
        self.server, self.port = server, port
        query = urlencode({"nick": nick, "version": version, "public": int(public)})
        self.control = connect(f"{server}/host?{query}", open_timeout=90)
        self.code = json.loads(self.control.recv())["id"]
        start(self.run)
    def run(self):
        for message in self.control:
            start(self.guest, json.loads(message)["open"])
    def guest(self, cid):
        ws = connect(f"{self.server}/pipe?id={cid}", max_size=None)
        pump(socket.create_connection(("127.0.0.1", self.port)), ws)
    def close(self):
        self.control.close()

def join(server, code):
    listener = socket.create_server(("127.0.0.1", 0))
    def accept():
        while True:
            try:
                sock, _ = listener.accept()
            except OSError:
                return
            start(lambda s: pump(s, connect(f"{server}/join?id={quote(code)}", max_size=None, open_timeout=90)), sock)
    start(accept)
    return listener, listener.getsockname()[1]
