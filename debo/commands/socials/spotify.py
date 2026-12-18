import discord, aiohttp, json
from commands.socials.components import reply_embed
from datetime import datetime, timezone

with open('./config.json') as f:
    _cfg = json.load(f)
API_KEY = _cfg.get('nerveApiKey', '')
BASE = 'https://api.nerve.wtf'
HEADERS = {'x-api-key': API_KEY}

NAME = 'spotify'
ALIASES = ['sp']
DESCRIPTION = 'Spotify track, album, artist, playlist, and search'

async def _get(session, path, **params):
    async with session.get(f'{BASE}{path}', headers=HEADERS, params=params) as r:
        return await r.json()

async def execute(ctx, *, args=None):
    parts = args.split() if args else []
    sub = parts[0].lower() if parts else 'help'

    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False)) as s:
        if sub == 'track' and len(parts) >= 2:
            url = parts[1]
            data = await _get(s, '/v1/spotify/track', url=url)
            if not data.get('success'):
                return await ctx.reply('Track not found.')
            d = data['data']
            artists = ', '.join(a['name'] for a in d.get('artists', []))
            duration = f"{d.get('duration_ms', 0) // 60000}:{(d.get('duration_ms', 0) % 60000) // 1000:02d}"
            e = discord.Embed(title=d.get('name', 'Unknown'), url=d.get('external_urls', {}).get('spotify', url), color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.add_field(name='Artist(s)', value=artists or 'N/A', inline=True)
            e.add_field(name='Album', value=d.get('album', {}).get('name', 'N/A'), inline=True)
            e.add_field(name='Duration', value=duration, inline=True)
            e.add_field(name='Popularity', value=f"{d.get('popularity', 0)}/100", inline=True)
            e.add_field(name='Explicit', value='✅' if d.get('explicit') else '❌', inline=True)
            if d.get('album', {}).get('image_url'):
                e.set_image(url=d['album']['image_url'])
            return await reply_embed(ctx, e)

        elif sub == 'album' and len(parts) >= 2:
            url = parts[1]
            data = await _get(s, '/v1/spotify/album', url=url)
            if not data.get('success'):
                return await ctx.reply('Album not found.')
            d = data['data']
            artists = ', '.join(a['name'] for a in d.get('artists', []))
            e = discord.Embed(title=d.get('name', 'Unknown'), url=d.get('external_urls', {}).get('spotify', url), color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.add_field(name='Artist(s)', value=artists or 'N/A', inline=True)
            e.add_field(name='Tracks', value=d.get('total_tracks', 0), inline=True)
            e.add_field(name='Released', value=d.get('release_date', 'N/A'), inline=True)
            e.add_field(name='Label', value=d.get('label', 'N/A'), inline=True)
            if d.get('image_url'):
                e.set_image(url=d['image_url'])
            return await reply_embed(ctx, e)

        elif sub == 'artist' and len(parts) >= 2:
            url = parts[1]
            data = await _get(s, '/v1/spotify/artist', url=url)
            if not data.get('success'):
                return await ctx.reply('Artist not found.')
            d = data['data']
            e = discord.Embed(title=d.get('name', 'Unknown'), url=d.get('external_urls', {}).get('spotify', url), color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.add_field(name='Followers', value=f"{d.get('followers', {}).get('total', 0):,}", inline=True)
            e.add_field(name='Popularity', value=f"{d.get('popularity', 0)}/100", inline=True)
            if d.get('genres'):
                e.add_field(name='Genres', value=', '.join(d['genres'][:5]), inline=False)
            if d.get('image_url'):
                e.set_image(url=d['image_url'])
            return await reply_embed(ctx, e)

        elif sub == 'playlist' and len(parts) >= 2:
            url = parts[1]
            data = await _get(s, '/v1/spotify/playlist', url=url)
            if not data.get('success'):
                return await ctx.reply('Playlist not found.')
            d = data['data']
            e = discord.Embed(title=d.get('name', 'Unknown'), url=d.get('external_urls', {}).get('spotify', url), color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.add_field(name='Owner', value=d.get('owner', {}).get('display_name', 'N/A'), inline=True)
            e.add_field(name='Tracks', value=d.get('tracks', {}).get('total', 0), inline=True)
            e.add_field(name='Followers', value=f"{d.get('followers', {}).get('total', 0):,}", inline=True)
            if d.get('description'):
                e.add_field(name='Description', value=d['description'][:300], inline=False)
            if d.get('image_url'):
                e.set_image(url=d['image_url'])
            return await reply_embed(ctx, e)

        elif sub == 'search' and len(parts) >= 2:
            query = ' '.join(parts[1:])
            data = await _get(s, '/v1/spotify/search', query=query, type='track', limit=5)
            if not data.get('success'):
                return await ctx.reply('Search failed.')
            tracks = data['data'].get('tracks', {}).get('items', [])
            if not tracks:
                return await ctx.reply(f'No results for `{query}`')
            e = discord.Embed(title=f'Spotify Search: {query}', color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            for t in tracks[:5]:
                artists = ', '.join(a['name'] for a in t.get('artists', []))
                e.add_field(name=t.get('name', 'Unknown'), value=f"{artists}: {t.get('album', {}).get('name', 'N/A')}", inline=False)
            return await reply_embed(ctx, e)

        else:
            e = discord.Embed(title='Spotify Commands', color=0xfdbbf5)
            e.add_field(name='`;spotify track <url>`', value='Track details', inline=False)
            e.add_field(name='`;spotify album <url>`', value='Album details', inline=False)
            e.add_field(name='`;spotify artist <url>`', value='Artist profile', inline=False)
            e.add_field(name='`;spotify playlist <url>`', value='Playlist details', inline=False)
            e.add_field(name='`;spotify search <query>`', value='Search tracks', inline=False)
            return await reply_embed(ctx, e)

def setup(bot):
    from discord.ext import commands
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    @commands.guild_only()
    async def _cmd(ctx, *, args: str = None):
        await execute(ctx, args=args)
