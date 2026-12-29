const http = require('http'), { randomUUID } = require('crypto'), { WebSocketServer } = require('ws');
const rooms = new Map(), waiting = new Map(), board = new Map();
const clean = () => board.forEach((v, k) => Date.now() - v.at > 30 * 60000 && board.delete(k));
const cut = (v, n) => String(v || '').replace(/[|<>\r\n]/g, '').trim().slice(0, n);
const server = http.createServer((req, res) => {
  res.setHeader('access-control-allow-origin', '*');
  if (req.url === '/board') {
    clean();
    if (req.method !== 'POST') return res.end(JSON.stringify([...board.values()].map(({ nick, tag, address }) => ({ nick, tag, address }))));
    let body = '';
    req.on('data', d => { body += d; if (body.length > 1000) req.destroy(); });
    req.on('end', () => {
      try {
        const p = JSON.parse(body), id = cut(p.id, 40), entry = { nick: cut(p.nick, 16), tag: cut(p.tag, 20), address: cut(p.address, 64), at: Date.now() };
        if (!id) throw 0;
        if (p.remove) { board.delete(id); return res.end('ok'); }
        if (!entry.nick || (entry.address && !/^[a-z0-9.-]+(:\d{1,5})?$/i.test(entry.address))) throw 0;
        if (board.size >= 200) board.delete(board.keys().next().value);
        board.set(id, entry); res.end('ok');
      } catch { res.statusCode = 400; res.end('bad'); }
    });
    return;
  }
  if (req.url !== '/players') return res.end('ok');
  res.setHeader('content-type', 'application/json');
  res.end(JSON.stringify([...rooms].filter(([, r]) => r.open).map(([id, r]) => ({ id, nick: r.nick, version: r.version }))));
});
const wss = new WebSocketServer({ server, maxPayload: 4 << 20 });
wss.on('connection', (ws, req) => {
  const url = new URL(req.url, 'http://x'), q = url.searchParams, id = q.get('id');
  ws.alive = true; ws.on('pong', () => ws.alive = true); ws.on('error', () => {});
  if (url.pathname === '/host') {
    const code = randomUUID().slice(0, 8);
    rooms.set(code, { ws, nick: (q.get('nick') || 'Player').slice(0, 16), version: (q.get('version') || '').slice(0, 32), open: q.get('public') === '1' });
    ws.on('close', () => rooms.delete(code));
    ws.send(JSON.stringify({ id: code }));
  } else if (url.pathname === '/join' && rooms.has(id)) {
    const cid = randomUUID(), guest = { ws, buffer: [] };
    waiting.set(cid, guest);
    ws.on('message', d => guest.peer ? guest.peer.send(d) : guest.buffer.length < 50 ? guest.buffer.push(d) : ws.close());
    ws.on('close', () => { waiting.delete(cid); guest.peer?.close(); });
    rooms.get(id).ws.send(JSON.stringify({ open: cid }));
  } else if (url.pathname === '/pipe' && waiting.has(id)) {
    const guest = waiting.get(id); waiting.delete(id); guest.peer = ws;
    guest.buffer.forEach(d => ws.send(d));
    ws.on('message', d => guest.ws.send(d));
    ws.on('close', () => guest.ws.close());
  } else ws.close();
});
setInterval(() => wss.clients.forEach(ws => { if (!ws.alive) return ws.terminate(); ws.alive = false; ws.ping(); }), 30000);
server.listen(process.env.PORT || 10000, '0.0.0.0');
