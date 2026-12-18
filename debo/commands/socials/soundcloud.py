import discord, aiohttp, json
from commands.socials.components import reply_embed
from datetime import datetime, timezone

with open('./config.json') as f:
    _cfg = json.load(f)
API_KEY = _cfg.get('nerveApiKey', '')
BASE = 'https://api.nerve.wtf'
HEADERS = {'x-api-key': API_KEY}

NAME = 'soundcloud'
ALIASES = ['sc']
DESCRIPTION = 'SoundCloud artist profile, tracks, and track details'

async def _get(session, path, **params):
    async with session.get(f'{BASE}{path}', headers=HEADERS, params=params) as r:
        return await r.json()

async def execute(ctx, *, args=None):
    parts = args.split() if args else []
    sub = parts[0].lower() if parts else 'help'

    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False)) as s:
        if sub == 'artist' and len(parts) >= 2:
            handle = parts[1]
            data = await _get(s, '/v1/soundcloud/artist', handle=handle)
            if not data.get('success'):
                return await ctx.reply(f'Artist not found: `{handle}`')
            d = data['data']
            e = discord.Embed(title=d.get('full_name') or d.get('username', handle), url=d.get('permalink_url', ''), color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.add_field(name='Followers', value=f"{d.get('followers_count', 0):,}", inline=True)
            e.add_field(name='Following', value=f"{d.get('followings_count', 0):,}", inline=True)
            e.add_field(name='Tracks', value=f"{d.get('track_count', 0):,}", inline=True)
            if d.get('description'):
                e.add_field(name='Bio', value=d['description'][:500], inline=False)
            if d.get('avatar_url'):
                e.set_thumbnail(url=d['avatar_url'])
            return await reply_embed(ctx, e)

        elif sub == 'tracks' and len(parts) >= 2:
            handle = parts[1]
            data = await _get(s, '/v1/soundcloud/artist/tracks', handle=handle)
            if not data.get('success') or not data['data'].get('tracks'):
                return await ctx.reply(f'No tracks found for `{handle}`')
            e = discord.Embed(title=f"{handle}'s Tracks", color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            for t in data['data']['tracks'][:8]:
                e.add_field(name=t.get('title', 'Unknown'), value=f"▶️ {t.get('playback_count', 0):,} | ❤️ {t.get('likes_count', 0):,}", inline=False)
            return await reply_embed(ctx, e)

        elif sub == 'track' and len(parts) >= 2:
            url = parts[1]
            data = await _get(s, '/v1/soundcloud/track', url=url)
            if not data.get('success'):
                return await ctx.reply('Track not found.')
            d = data['data']
            duration = f"{d.get('duration', 0) // 60000}:{(d.get('duration', 0) % 60000) // 1000:02d}"
            e = discord.Embed(title=d.get('title', 'Unknown'), url=d.get('permalink_url', url), color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.add_field(name='Artist', value=d.get('user', {}).get('username', 'N/A'), inline=True)
            e.add_field(name='Plays', value=f"{d.get('playback_count', 0):,}", inline=True)
            e.add_field(name='Likes', value=f"{d.get('likes_count', 0):,}", inline=True)
            e.add_field(name='Reposts', value=f"{d.get('reposts_count', 0):,}", inline=True)
            e.add_field(name='Duration', value=duration, inline=True)
            if d.get('genre'):
                e.add_field(name='Genre', value=d['genre'], inline=True)
            if d.get('artwork_url'):
                e.set_thumbnail(url=d['artwork_url'])
            return await reply_embed(ctx, e)

        else:
            e = discord.Embed(title='SoundCloud Commands', color=0xfdbbf5)
            e.add_field(name='`;soundcloud artist <handle>`', value='Artist profile', inline=False)
            e.add_field(name='`;soundcloud tracks <handle>`', value='Artist tracks', inline=False)
            e.add_field(name='`;soundcloud track <url>`', value='Track details', inline=False)
            return await reply_embed(ctx, e)

def setup(bot):
    from discord.ext import commands
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    @commands.guild_only()
    async def _cmd(ctx, *, args: str = None):
        await execute(ctx, args=args)
