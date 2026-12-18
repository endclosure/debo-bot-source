import discord, aiohttp, json
from commands.socials.components import reply_embed
from datetime import datetime, timezone

with open('./config.json') as f:
    _cfg = json.load(f)
API_KEY = _cfg.get('nerveApiKey', '')
BASE = 'https://api.nerve.wtf'
HEADERS = {'x-api-key': API_KEY}

NAME = 'telegram'
ALIASES = ['tg']
DESCRIPTION = 'Telegram public channel info and posts'

async def _get(session, path, **params):
    async with session.get(f'{BASE}{path}', headers=HEADERS, params=params) as r:
        return await r.json()

async def execute(ctx, *, args=None):
    parts = args.split() if args else []
    sub = parts[0].lower() if parts else 'help'

    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False)) as s:
        if sub == 'channel' and len(parts) >= 2:
            channel = parts[1].lstrip('@')
            data = await _get(s, '/v1/telegram/channel', channel=channel)
            if not data.get('success'):
                return await ctx.reply(f'Channel not found: `{channel}`')
            d = data['data']
            e = discord.Embed(title=d.get('title', channel), url=f'https://t.me/{channel}', color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.add_field(name='Subscribers', value=f"{d.get('subscribers', 0):,}", inline=True)
            e.add_field(name='Photos', value=f"{d.get('photos', 0):,}", inline=True)
            e.add_field(name='Videos', value=f"{d.get('videos', 0):,}", inline=True)
            if d.get('description'):
                e.add_field(name='Description', value=d['description'][:500], inline=False)
            if d.get('photo'):
                e.set_thumbnail(url=d['photo'])
            return await reply_embed(ctx, e)

        elif sub == 'posts' and len(parts) >= 2:
            channel = parts[1].lstrip('@')
            data = await _get(s, '/v1/telegram/channel/posts', channel=channel)
            if not data.get('success') or not data['data'].get('posts'):
                return await ctx.reply(f'No posts found for `{channel}`')
            e = discord.Embed(title=f"@{channel}'s Posts", color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            for p in data['data']['posts'][:5]:
                text = (p.get('text') or 'Media post')[:200]
                e.add_field(name=text, value=f"👁 {p.get('views', 0):,}", inline=False)
            return await reply_embed(ctx, e)

        else:
            e = discord.Embed(title='Telegram Commands', color=0xfdbbf5)
            e.add_field(name='`;telegram channel <username>`', value='Channel info', inline=False)
            e.add_field(name='`;telegram posts <username>`', value='Recent posts', inline=False)
            return await reply_embed(ctx, e)

def setup(bot):
    from discord.ext import commands
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    @commands.guild_only()
    async def _cmd(ctx, *, args: str = None):
        await execute(ctx, args=args)
