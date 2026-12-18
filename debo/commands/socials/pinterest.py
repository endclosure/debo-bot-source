import discord, aiohttp, json
from commands.socials.components import reply_embed
from datetime import datetime, timezone

with open('./config.json') as f:
    _cfg = json.load(f)
API_KEY = _cfg.get('nerveApiKey', '')
BASE = 'https://api.nerve.wtf'
HEADERS = {'x-api-key': API_KEY}

NAME = 'pinterest'
ALIASES = ['pin']
DESCRIPTION = 'Search Pinterest for pins'

async def _get(session, path, **params):
    async with session.get(f'{BASE}{path}', headers=HEADERS, params=params) as r:
        return await r.json()

async def execute(ctx, *, args=None):
    if not args:
        return await ctx.reply('Usage: `;pinterest <query>`')

    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False)) as s:
        data = await _get(s, '/v1/pinterest/search', query=args)
        if not data.get('success') or not data['data'].get('pins'):
            return await ctx.reply(f'No results for `{args}`')
        pins = data['data']['pins']
        e = discord.Embed(title=f'Pinterest: {args}', color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
        for p in pins[:6]:
            title = p.get('title') or p.get('description', 'No description')
            title = title[:80]
            pinner = p.get('pinner', {}).get('username', 'unknown')
            board = p.get('board', {}).get('name', 'N/A')
            e.add_field(name=title, value=f"📌 {pinner}: {board}", inline=False)
        if pins and pins[0].get('images', {}).get('orig', {}).get('url'):
            e.set_image(url=pins[0]['images']['orig']['url'])
        return await reply_embed(ctx, e)

def setup(bot):
    from discord.ext import commands
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    @commands.guild_only()
    async def _cmd(ctx, *, args: str = None):
        await execute(ctx, args=args)
