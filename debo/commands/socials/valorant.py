import discord, aiohttp, json
from commands.socials.components import reply_embed
from datetime import datetime, timezone

with open('./config.json') as f:
    _cfg = json.load(f)
API_KEY = _cfg.get('nerveApiKey', '')
BASE = 'https://api.nerve.wtf'
HEADERS = {'x-api-key': API_KEY}

NAME = 'valorant'
ALIASES = ['val']
DESCRIPTION = 'Valorant account, MMR, and match history'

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
        if sub == 'account' and len(parts) >= 2:
            riot_id = parts[1]
            if '#' not in riot_id:
                return await ctx.reply('Usage: `;valorant account <Name#Tag>`')
            name, tag = riot_id.split('#', 1)
            data = await _get(s, '/v1/valorant/account', name=name, tag=tag)
            if not data.get('success'):
                return await ctx.reply(f'Account not found: `{riot_id}`\n`{_err(data)}`')
            d = data.get('data') or {}
            pname = _f(d, 'name', 'gameName', 'game_name', default=name)
            ptag = _f(d, 'tag', 'tagLine', 'tag_line', default=tag)
            level = _f(d, 'account_level', 'accountLevel', 'level', default='N/A')
            region = _f(d, 'region', default='N/A')
            card = _f(d, 'card', default={})
            card_img = _f(card, 'small', 'wide', 'large', default=None) if isinstance(card, dict) else None
            e = discord.Embed(title=f'{pname}#{ptag}', color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.add_field(name='Level', value=str(level), inline=True)
            e.add_field(name='Region', value=str(region).upper(), inline=True)
            if card_img:
                e.set_thumbnail(url=card_img)
            return await reply_embed(ctx, e)

        elif sub == 'mmr' and len(parts) >= 3:
            riot_id = parts[1]
            affinity = parts[2].lower()
            if '#' not in riot_id:
                return await ctx.reply('Usage: `;valorant mmr <Name#Tag> <region>`')
            name, tag = riot_id.split('#', 1)
            data = await _get(s, '/v1/valorant/mmr', name=name, tag=tag, affinity=affinity)
            if not data.get('success'):
                return await ctx.reply(f'MMR not found for `{riot_id}`\n`{_err(data)}`')
            d = data.get('data') or {}
            current = _f(d, 'current_data', 'currentData', 'current', default=d)
            if not isinstance(current, dict):
                current = d
            rank = _f(current, 'currenttierpatched', 'currentTierPatched', 'rank', 'tier', default='Unranked')
            rr = _f(current, 'ranking_in_tier', 'rankingInTier', 'rr', 'points', default=0)
            elo = _f(current, 'elo', 'mmr', default=0)
            images = _f(current, 'images', 'rankImages', default={})
            rank_img = _f(images, 'small', 'large', default=None) if isinstance(images, dict) else None
            pname = _f(d, 'name', 'gameName', default=name)
            ptag = _f(d, 'tag', 'tagLine', default=tag)
            e = discord.Embed(title=f'MMR: {pname}#{ptag}', color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.add_field(name='Rank', value=str(rank), inline=True)
            e.add_field(name='RR', value=_fmt(rr), inline=True)
            e.add_field(name='ELO', value=_fmt(elo), inline=True)
            if rank_img:
                e.set_thumbnail(url=rank_img)
            return await reply_embed(ctx, e)

        elif sub == 'matches' and len(parts) >= 3:
            riot_id = parts[1]
            affinity = parts[2].lower()
            if '#' not in riot_id:
                return await ctx.reply('Usage: `;valorant matches <Name#Tag> <region>`')
            name, tag = riot_id.split('#', 1)
            data = await _get(s, '/v1/valorant/matches', name=name, tag=tag, affinity=affinity, size=5)
            if not data.get('success'):
                return await ctx.reply(f'No matches found for `{riot_id}`\n`{_err(data)}`')
            d = data.get('data') or {}
            matches = _f(d, 'matches', 'data', 'items', default=[])
            if not matches:
                return await ctx.reply(f'No matches found for `{riot_id}`')
            e = discord.Embed(title=f'Recent Matches: {name}#{tag}', color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            for m in matches[:5]:
                meta = _f(m, 'metadata', default={})
                map_name = _f(meta, 'map', 'mapName', 'map_name', default='Unknown') if isinstance(meta, dict) else 'Unknown'
                players = _f(m, 'players', default={})
                all_players = _f(players, 'all_players', 'allPlayers', default=[]) if isinstance(players, dict) else []
                player = next((p for p in all_players if isinstance(p, dict) and _f(p, 'name', 'gameName', default='').lower() == name.lower()), {})
                stats = _f(player, 'stats', default={})
                kills = _f(stats, 'kills', default=0) if isinstance(stats, dict) else 0
                deaths = _f(stats, 'deaths', default=0) if isinstance(stats, dict) else 0
                assists = _f(stats, 'assists', default=0) if isinstance(stats, dict) else 0
                agent = _f(player, 'character', 'agent', 'agentName', default='N/A')
                teams = _f(m, 'teams', default={})
                won = False
                if isinstance(teams, dict):
                    for team_data in teams.values():
                        if isinstance(team_data, dict) and team_data.get('has_won'):
                            won = True
                            break
                e.add_field(
                    name=f'{map_name}: {"Win" if won else "Loss"}',
                    value=f'K/D/A: {kills}/{deaths}/{assists} | Agent: {agent}',
                    inline=False
                )
            return await reply_embed(ctx, e)

        else:
            e = discord.Embed(title='Valorant Commands', color=0xfdbbf5)
            e.add_field(name='`;valorant account <Name#Tag>`', value='Account profile', inline=False)
            e.add_field(name='`;valorant mmr <Name#Tag> <region>`', value='Rank & RR (regions: na/eu/ap/kr/br/latam)', inline=False)
            e.add_field(name='`;valorant matches <Name#Tag> <region>`', value='Recent match history', inline=False)
            return await reply_embed(ctx, e)

def setup(bot):
    from discord.ext import commands
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    @commands.guild_only()
    async def _cmd(ctx, *, args: str = None):
        await execute(ctx, args=args)
