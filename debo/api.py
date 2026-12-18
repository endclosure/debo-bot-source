from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import threading
import urllib.parse
import asyncio

_bot_client = None
_bot_manager = None
_cached_shards = []


def set_client(client):
    global _bot_client, _bot_manager
    _bot_client = client


def set_manager(m):
    global _bot_manager
    if not m:
        return
    _bot_manager = m


def update_shards(shards):
    global _cached_shards
    _cached_shards = shards if isinstance(shards, list) else []


def _get_shards():
    if _cached_shards:
        return _cached_shards
    if _bot_client and _bot_client.is_ready():
        guilds = len(_bot_client.guilds)
        users = sum(g.member_count or 0 for g in _bot_client.guilds)
        return [{'id': 0, 'status': 'online', 'ping': _bot_client.latency * 1000, 'guilds': guilds, 'users': users}]
    return []


def _get_totals():
    shards = _get_shards()
    return {
        'guilds': sum(s.get('guilds', 0) for s in shards),
        'users': sum(s.get('users', 0) for s in shards),
    }


class APIHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, code, data):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()

    def _read_body(self):
        length = int(self.headers.get('Content-Length', 0))
        try:
            return json.loads(self.rfile.read(length)) if length else {}
        except Exception:
            return {}

    def do_POST(self):
        if self.path == '/api/shards':
            body = self._read_body()
            update_shards(body.get('shards', []))
            self._send_json(200, {})
            return

        if self.path == '/music/shard_send':
            body = self._read_body()
            guild_id = int(body.get('guildId', 0))
            payload = body.get('payload')
            if _bot_client and payload and guild_id:
                guild = _bot_client.get_guild(guild_id)
                if guild and guild.shard_id is not None:
                    import asyncio
                    coro = _bot_client.ws.send_as_json(payload)
                    asyncio.run_coroutine_threadsafe(coro, _bot_client.loop)
            self._send_json(200, {'ok': True})
            return

        if self.path == '/player/skip':
            body = self._read_body()
            self._send_json(200, {'ok': True})
            return

        if self.path == '/player/previous':
            self._send_json(200, {'ok': True})
            return

        if self.path == '/player/pause':
            self._send_json(200, {'ok': True})
            return

        if self.path == '/player/resume':
            self._send_json(200, {'ok': True})
            return

        self._send_json(404, {})

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        path = parsed.path

        if path == '/endpoints/status':
            shards = _get_shards()
            shard = shards[0] if shards else {}
            is_ready = _bot_client and _bot_client.is_ready()
            self._send_json(200, {
                'status': shard.get('status', 'online' if is_ready else 'offline'),
                'latency': shard.get('ping', 0),
                'shards': [{'id': s.get('id'), 'latency': s.get('ping'), 'guilds': s.get('guilds'),
                             'users': s.get('users'), 'status': s.get('status', 'online')} for s in shards],
            })
            return

        if path == '/stats':
            self._send_json(200, _get_totals())
            return

        if path == '/endpoints/guilds':
            guilds = []
            if _bot_client and _bot_client.is_ready():
                for g in _bot_client.guilds:
                    guilds.append({
                        'id': str(g.id),
                        'name': g.name,
                        'icon': str(g.icon.url) if g.icon else None,
                        'memberCount': g.member_count or 0,
                    })
            self._send_json(200, guilds)
            return

        if path.startswith('/endpoints/user'):
            uid = params.get('id', [None])[0]
            if not uid:
                self._send_json(400, {'error': 'Missing user id'})
                return
            if not (_bot_client and _bot_client.is_ready()):
                self._send_json(503, {'error': 'Bot is not ready yet'})
                return
            self._send_json(200, {'id': uid, 'username': 'unknown', 'avatar': None, 'banner': None, 'bio': None, 'customStatus': None, 'mutualServers': []})
            return

        if path.startswith('/player/active'):
            self._send_json(200, {'managerReady': False, 'playerCount': 0, 'players': []})
            return

        if path.startswith('/player/nowplaying'):
            guild_id = params.get('guildId', [None])[0]
            if not guild_id:
                self._send_json(400, {'error': 'Missing guildId'})
                return
            self._send_json(200, {'song': None, 'queue': [], 'paused': False, 'reason': 'no_manager', 'playerCount': 0, 'playingGuilds': []})
            return

        if path == '/player/guilds':
            guild_ids = [str(g.id) for g in _bot_client.guilds] if _bot_client else []
            self._send_json(200, {'guildIds': guild_ids})
            return

        self._send_json(404, {})


def start_api():
    server = HTTPServer(('0.0.0.0', 3002), APIHandler)
    print('Running on port 3002')
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


if __name__ == '__main__':
    start_api()
    import time
    while True:
        time.sleep(1)
