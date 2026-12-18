import re
import time
import json

with open('./config.json') as f:
    config = json.load(f)

BOT_OWNERS = {'1447292903654428733', '1487652288020353024', '1567824321836089354'}
BLOCKED_COMMANDS = {'eval', 'exec', 'shell', 'sh', 'run', 'sudo'}

CMD_LIMIT = 8
CMD_WINDOW = 5.0
GUILD_LIMIT = 40
GUILD_WINDOW = 5.0

_cmd_cooldowns = {}
_guild_cooldowns = {}

INJECTION_PATTERNS = [
    re.compile(r'eval\s*\(', re.I),
    re.compile(r'require\s*\(', re.I),
    re.compile(r'process\.(env|exit|kill)', re.I),
    re.compile(r'child_process', re.I),
    re.compile(r'fs\.(write|unlink|rm|delete)', re.I),
    re.compile(r'\.token', re.I),
]


def is_owner(user_id):
    return str(user_id) in BOT_OWNERS


def is_dangerous(command_name):
    return command_name.lower() in BLOCKED_COMMANDS


def is_rate_limited(user_id, guild_id=None):
    now = time.time()

    if guild_id:
        g_times = [t for t in _guild_cooldowns.get(guild_id, []) if now - t < GUILD_WINDOW]
        g_times.append(now)
        _guild_cooldowns[guild_id] = g_times
        if len(g_times) > GUILD_LIMIT:
            return 'guild'

    times = [t for t in _cmd_cooldowns.get(user_id, []) if now - t < CMD_WINDOW]
    times.append(now)
    _cmd_cooldowns[user_id] = times
    if len(times) > CMD_LIMIT:
        return 'user'

    return False


def contains_code_injection(content):
    return any(p.search(content) for p in INJECTION_PATTERNS)
