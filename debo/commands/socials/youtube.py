import discord, aiohttp, json
from commands.socials.components import reply_embed
from datetime import datetime, timezone

with open('./config.json') as f:
    _cfg = json.load(f)
API_KEY = _cfg.get('nerveApiKey', '')
BASE = 'https://api.nerve.wtf'
HEADERS = {'x-api-key': API_KEY}

NAME = 'youtube'
ALIASES = ['yt']
DESCRIPTION = 'YouTube channel, videos, video details, and search'

async def _get(session, path, **params):
    async with session.get(f'{BASE}{path}', headers=HEADERS, params=params) as r:
        return await r.json()

async def execute(ctx, *, args=None):
    parts = args.split() if args else []
    sub = parts[0].lower() if parts else 'help'

    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False)) as s:
        if sub == 'channel' and len(parts) >= 2:
            handle = parts[1]
            data = await _get(s, '/v1/youtube/channel', handle=handle)
            if not data.get('success'):
                return await ctx.reply(f'Channel not found: `{handle}`')
            d = data['data']
            stats = d.get('statistics', {})
            e = discord.Embed(title=d.get('snippet', {}).get('title', handle), url=f'https://www.youtube.com/{handle}', color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.add_field(name='Subscribers', value=f"{int(stats.get('subscriberCount', 0)):,}", inline=True)
            e.add_field(name='Total Views', value=f"{int(stats.get('viewCount', 0)):,}", inline=True)
            e.add_field(name='Videos', value=f"{int(stats.get('videoCount', 0)):,}", inline=True)
            desc = d.get('snippet', {}).get('description', '')
            if desc:
                e.add_field(name='Description', value=desc[:300], inline=False)
            thumb = d.get('snippet', {}).get('thumbnails', {}).get('high', {}).get('url')
            if thumb:
                e.set_thumbnail(url=thumb)
            return await reply_embed(ctx, e)

        elif sub == 'videos' and len(parts) >= 2:
            handle = parts[1]
            data = await _get(s, '/v1/youtube/channel/videos', handle=handle, max_results=6)
            if not data.get('success') or not data['data'].get('videos'):
                return await ctx.reply(f'No videos found for `{handle}`')
            e = discord.Embed(title=f"{handle}'s Videos", color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            for v in data['data']['videos'][:6]:
                title = v.get('title', 'Unknown')[:80]
                stats = v.get('statistics', {})
                e.add_field(name=title, value=f"👁 {int(stats.get('viewCount', 0)):,} | ❤️ {int(stats.get('likeCount', 0)):,}", inline=False)
            return await reply_embed(ctx, e)

        elif sub == 'video' and len(parts) >= 2:
            url = parts[1]
            data = await _get(s, '/v1/youtube/video', url=url)
            if not data.get('success'):
                return await ctx.reply('Video not found.')
            d = data['data']
            snippet = d.get('snippet', {})
            stats = d.get('statistics', {})
            e = discord.Embed(title=snippet.get('title', 'Unknown')[:256], url=url, color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.add_field(name='Channel', value=snippet.get('channelTitle', 'N/A'), inline=True)
            e.add_field(name='Views', value=f"{int(stats.get('viewCount', 0)):,}", inline=True)
            e.add_field(name='Likes', value=f"{int(stats.get('likeCount', 0)):,}", inline=True)
            e.add_field(name='Comments', value=f"{int(stats.get('commentCount', 0)):,}", inline=True)
            thumb = snippet.get('thumbnails', {}).get('high', {}).get('url')
            if thumb:
                e.set_image(url=thumb)
            return await reply_embed(ctx, e)

        elif sub == 'search' and len(parts) >= 2:
            query = ' '.join(parts[1:])
            data = await _get(s, '/v1/youtube/search', query=query, max_results=5)
            if not data.get('success') or not data['data'].get('items'):
                return await ctx.reply(f'No results for `{query}`')
            e = discord.Embed(title=f'YouTube Search: {query}', color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            for item in data['data']['items'][:5]:
                snippet = item.get('snippet', {})
                vid_id = item.get('id', {}).get('videoId', '')
                url_val = f'https://youtu.be/{vid_id}' if vid_id else ''
                e.add_field(name=snippet.get('title', 'Unknown')[:80], value=f"{snippet.get('channelTitle', '')}{f': {url_val}' if url_val else ''}", inline=False)
            return await reply_embed(ctx, e)

        else:
            e = discord.Embed(title='YouTube Commands', color=0xfdbbf5)
            e.add_field(name='`;youtube channel <handle>`', value='Channel profile', inline=False)
            e.add_field(name='`;youtube videos <handle>`', value='Recent videos', inline=False)
            e.add_field(name='`;youtube video <url>`', value='Video details', inline=False)
            e.add_field(name='`;youtube search <query>`', value='Search videos', inline=False)
            return await reply_embed(ctx, e)

def setup(bot):
    from discord.ext import commands
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    @commands.guild_only()
    async def _cmd(ctx, *, args: str = None):
        await execute(ctx, args=args)
