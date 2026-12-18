import discord, aiohttp, json
from commands.socials.components import reply_embed
from datetime import datetime, timezone

with open('./config.json') as f:
    _cfg = json.load(f)
API_KEY = _cfg.get('nerveApiKey', '')
BASE = 'https://api.nerve.wtf'
HEADERS = {'x-api-key': API_KEY}

NAME = 'roblox'
ALIASES = ['rbx']
DESCRIPTION = 'Roblox user profile, avatar, games, groups, and presence'

async def _get(session, path, **params):
    async with session.get(f'{BASE}{path}', headers=HEADERS, params=params) as r:
        return await r.json()

def _f(d, *keys, default=None):
    for k in keys:
        if k in d:
            return d[k]
    return default

def _fmt(n):
    try: return f'{int(n):,}'
    except: return str(n) if n is not None else '0'

def _err(data): return data.get('error') or 'Unknown error'

async def execute(ctx, *, args=None):
    parts = args.split() if args else []
    sub = parts[0].lower() if parts else 'help'

    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False)) as s:
        if sub == 'user' and len(parts) >= 2:
            username = parts[1]
            data = await _get(s, '/v1/roblox/user', username=username)
            if not data.get('success'):
                return await ctx.reply(f'User not found: `{username}`\n`{_err(data)}`')
            d = data.get('data') or {}
            uid = _f(d, 'id', 'userId', 'user_id')
            display = _f(d, 'displayName', 'display_name', 'name', 'username', default=username)
            uname = _f(d, 'name', 'username', default=username)
            followers = _f(d, 'followerCount', 'followers', 'follower_count', default=0)
            friends = _f(d, 'friendCount', 'friends', 'friend_count', default=0)
            verified = _f(d, 'hasVerifiedBadge', 'verified', 'is_verified', default=False)
            banned = _f(d, 'isBanned', 'banned', 'is_banned', default=False)
            bio = _f(d, 'description', 'bio', 'about', default='')
            url = f'https://www.roblox.com/users/{uid}/profile' if uid else f'https://www.roblox.com/search/users?keyword={username}'
            e = discord.Embed(title=display, url=url, color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.add_field(name='Username', value=uname, inline=True)
            e.add_field(name='Followers', value=_fmt(followers), inline=True)
            e.add_field(name='Friends', value=_fmt(friends), inline=True)
            e.add_field(name='Verified', value='✅' if verified else '❌', inline=True)
            e.add_field(name='Banned', value='✅' if banned else '❌', inline=True)
            if bio:
                e.add_field(name='Bio', value=str(bio)[:500], inline=False)
            avatar = await _get(s, '/v1/roblox/user/avatar', username=username)
            if avatar.get('success'):
                av = avatar.get('data') or {}
                thumb = _f(av, 'headshot', 'headshotUrl', 'headshot_url', 'avatar', 'avatarUrl', 'avatar_url')
                if thumb:
                    e.set_thumbnail(url=thumb)
            return await reply_embed(ctx, e)

        elif sub == 'games' and len(parts) >= 2:
            username = parts[1]
            data = await _get(s, '/v1/roblox/user/games', username=username)
            if not data.get('success'):
                return await ctx.reply(f'Failed: `{_err(data)}`')
            d = data.get('data') or {}
            games = _f(d, 'games', 'data', 'items', default=[])
            if not games:
                return await ctx.reply(f'No games found for `{username}`')
            e = discord.Embed(title=f"{username}'s Roblox Games", color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            for g in games[:8]:
                name_val = _f(g, 'name', 'title', default='Unknown')
                visits = _f(g, 'visits', 'visit_count', 'placeVisits', default=0)
                playing = _f(g, 'playing', 'playing_count', 'playerCount', default=0)
                e.add_field(name=str(name_val)[:80], value=f'Visits: {_fmt(visits)} | Playing: {_fmt(playing)}', inline=False)
            return await reply_embed(ctx, e)

        elif sub == 'groups' and len(parts) >= 2:
            username = parts[1]
            data = await _get(s, '/v1/roblox/user/groups', username=username)
            if not data.get('success'):
                return await ctx.reply(f'Failed: `{_err(data)}`')
            d = data.get('data') or {}
            groups = _f(d, 'groups', 'data', 'items', default=[])
            if not groups:
                return await ctx.reply(f'No groups found for `{username}`')
            e = discord.Embed(title=f"{username}'s Roblox Groups", color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            for g in groups[:10]:
                grp = _f(g, 'group', 'groupData', default=g)
                role = _f(g, 'role', 'roleData', default={})
                grp_name = _f(grp, 'name', default='Unknown') if isinstance(grp, dict) else str(grp)
                role_name = _f(role, 'name', default='N/A') if isinstance(role, dict) else str(role)
                rank = _f(role, 'rank', 'rankId', default='?') if isinstance(role, dict) else '?'
                e.add_field(name=str(grp_name)[:80], value=f'Role: {role_name} (Rank {rank})', inline=False)
            return await reply_embed(ctx, e)

        elif sub == 'presence' and len(parts) >= 2:
            username = parts[1]
            data = await _get(s, '/v1/roblox/user/presence', username=username)
            if not data.get('success'):
                return await ctx.reply(f'Failed: `{_err(data)}`')
            d = data.get('data') or {}
            status_map = {0: 'Offline', 1: 'Online', 2: 'In-Game', 3: 'In Studio'}
            ptype = _f(d, 'userPresenceType', 'presenceType', 'presence_type', 'status', default=0)
            location = _f(d, 'lastLocation', 'last_location', 'location', 'game', default=None)
            e = discord.Embed(title=f"{username}'s Presence", color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            status_val = status_map.get(ptype, str(ptype)) if isinstance(ptype, int) else str(ptype)
            e.add_field(name='Status', value=status_val, inline=True)
            if location:
                e.add_field(name='Location', value=str(location)[:200], inline=True)
            return await reply_embed(ctx, e)

        else:
            e = discord.Embed(title='Roblox Commands', color=0xfdbbf5)
            e.add_field(name='`;roblox user <username>`', value='User profile', inline=False)
            e.add_field(name='`;roblox games <username>`', value='User games', inline=False)
            e.add_field(name='`;roblox groups <username>`', value='User groups', inline=False)
            e.add_field(name='`;roblox presence <username>`', value='Online status', inline=False)
            return await reply_embed(ctx, e)

def setup(bot):
    from discord.ext import commands
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    @commands.guild_only()
    async def _cmd(ctx, *, args: str = None):
        await execute(ctx, args=args)
