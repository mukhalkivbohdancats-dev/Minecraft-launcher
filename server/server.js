const http = require('http'), { randomUUID } = require('crypto'), { WebSocketServer } = require('ws');
const rooms = new Map(), waiting = new Map();
const server = http.createServer((req, res) => {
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
