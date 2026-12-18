import discord, aiohttp, json
from commands.socials.components import reply_embed
from datetime import datetime, timezone

with open('./config.json') as f:
    _cfg = json.load(f)
API_KEY = _cfg.get('nerveApiKey', '')
BASE = 'https://api.nerve.wtf'
HEADERS = {'x-api-key': API_KEY}

NAME = 'tiktok'
ALIASES = ['tt']
DESCRIPTION = 'TikTok profile, posts, video, comments, transcript, and trending'

async def _get(session, path, **params):
    async with session.get(f'{BASE}{path}', headers=HEADERS, params=params) as r:
        return await r.json()

def _fmt(n):
    try:
        return f'{int(n):,}'
    except Exception:
        return str(n) if n is not None else '0'

def _find(d, *keys, default=None):
    """Try multiple possible key names and return the first match."""
    for k in keys:
        if k in d:
            return d[k]
    return default

async def execute(ctx, *, args=None):
    parts = args.split() if args else []
    sub = parts[0].lower() if parts else 'help'

    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False)) as s:

        if sub == 'profile' and len(parts) >= 2:
            username = parts[1].lstrip('@')
            data = await _get(s, '/v1/tiktok/profile', username=username)
            if not data.get('success'):
                return await ctx.reply(f'User not found: `{username}`\n`{data.get("error", "Unknown error")}`')
            d = data.get('data') or {}
            e = discord.Embed(
                title=_find(d, 'nickname', 'name', 'username', default=username),
                url=f'https://www.tiktok.com/@{username}',
                color=0xfdbbf5,
                timestamp=datetime.now(timezone.utc)
            )
            followers = _find(d, 'followerCount', 'followers', 'follower_count', 'fans', default=0)
            following = _find(d, 'followingCount', 'following', 'following_count', default=0)
            likes = _find(d, 'heartCount', 'heart', 'likeCount', 'likes', 'like_count', default=0)
            videos = _find(d, 'videoCount', 'videos', 'video_count', default=0)
            verified = _find(d, 'verified', 'is_verified', default=False)
            bio = _find(d, 'signature', 'bio', 'description', 'desc', default='')
            avatar = _find(d, 'avatarLarger', 'avatarMedium', 'avatar', 'avatar_url', default=None)

            e.add_field(name='Followers', value=_fmt(followers), inline=True)
            e.add_field(name='Following', value=_fmt(following), inline=True)
            e.add_field(name='Likes', value=_fmt(likes), inline=True)
            e.add_field(name='Videos', value=_fmt(videos), inline=True)
            e.add_field(name='Verified', value='✅' if verified else '❌', inline=True)
            if bio:
                e.add_field(name='Bio', value=str(bio)[:500], inline=False)
            if avatar:
                e.set_thumbnail(url=avatar)
            return await reply_embed(ctx, e)

        elif sub == 'posts' and len(parts) >= 2:
            username = parts[1].lstrip('@')
            data = await _get(s, '/v1/tiktok/posts', username=username)
            if not data.get('success'):
                return await ctx.reply(f'No posts found for `{username}`\n`{data.get("error", "Unknown error")}`')
            d = data.get('data') or {}
            videos = _find(d, 'videos', 'posts', 'items', 'data', default=[])
            if not videos:
                return await ctx.reply(f'No posts found for `{username}`')
            e = discord.Embed(title=f'@{username}\'s TikToks', color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            for v in videos[:6]:
                desc = _find(v, 'desc', 'description', 'title', 'caption', default='No description')
                stats = _find(v, 'stats', 'statistics', 'stat', default={})
                plays = _find(stats, 'playCount', 'play_count', 'views', 'view_count', default=0)
                likes = _find(stats, 'diggCount', 'like_count', 'likes', 'heart', default=0)
                shares = _find(stats, 'shareCount', 'share_count', 'shares', default=0)
                e.add_field(
                    name=str(desc)[:80],
                    value=f'👁 {_fmt(plays)} | ❤️ {_fmt(likes)} | 🔁 {_fmt(shares)}',
                    inline=False
                )
            return await reply_embed(ctx, e)

        elif sub == 'video' and len(parts) >= 2:
            url = parts[1]
            data = await _get(s, '/v1/tiktok/video', url=url)
            if not data.get('success'):
                return await ctx.reply(f'Failed to fetch video.\n`{data.get("error", "Unknown error")}`')
            d = data.get('data') or {}
            stats = _find(d, 'stats', 'statistics', 'stat', default={})
            author = _find(d, 'author', 'user', 'creator', default={})
            desc = _find(d, 'desc', 'description', 'title', 'caption', default='TikTok Video')
            plays = _find(stats, 'playCount', 'play_count', 'views', default=0)
            likes = _find(stats, 'diggCount', 'like_count', 'likes', default=0)
            comments = _find(stats, 'commentCount', 'comment_count', 'comments', default=0)
            shares = _find(stats, 'shareCount', 'share_count', 'shares', default=0)
            author_name = _find(author, 'uniqueId', 'username', 'nickname', 'name', default='unknown')
            cover = _find(d, 'video', default={})
            cover_url = _find(cover, 'cover', 'originCover', 'dynamicCover', default=None) if isinstance(cover, dict) else None

            e = discord.Embed(title=str(desc)[:256], url=url, color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.add_field(name='Author', value=f'@{author_name}', inline=True)
            e.add_field(name='Views', value=_fmt(plays), inline=True)
            e.add_field(name='Likes', value=_fmt(likes), inline=True)
            e.add_field(name='Comments', value=_fmt(comments), inline=True)
            e.add_field(name='Shares', value=_fmt(shares), inline=True)
            if cover_url:
                e.set_image(url=cover_url)
            return await reply_embed(ctx, e)

        elif sub == 'comments' and len(parts) >= 2:
            url = parts[1]
            data = await _get(s, '/v1/tiktok/comments', url=url)
            if not data.get('success'):
                return await ctx.reply(f'Failed to fetch comments.\n`{data.get("error", "Unknown error")}`')
            d = data.get('data') or {}
            comments = _find(d, 'comments', 'data', 'items', default=[])
            if not comments:
                return await ctx.reply('No comments found.')
            e = discord.Embed(title='TikTok Comments', url=url, color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            for c in comments[:8]:
                author = _find(c, 'user', 'author', default={})
                author_name = _find(author, 'uniqueId', 'username', 'nickname', default='unknown') if isinstance(author, dict) else str(author)
                text = _find(c, 'text', 'comment', 'content', default='')
                likes = _find(c, 'diggCount', 'like_count', 'likes', default=0)
                replies = _find(c, 'replyCommentTotal', 'reply_count', 'replies', default=0)
                e.add_field(
                    name=f'@{author_name}',
                    value=f'{str(text)[:200]}\n❤️ {_fmt(likes)} | 💬 {_fmt(replies)} replies',
                    inline=False
                )
            return await reply_embed(ctx, e)

        elif sub == 'transcript' and len(parts) >= 2:
            url = parts[1]
            data = await _get(s, '/v1/tiktok/video/transcript', url=url)
            if not data.get('success'):
                return await ctx.reply(f'Failed to fetch transcript.\n`{data.get("error", "Unknown error")}`')
            d = data.get('data') or {}
            lines = _find(d, 'transcript', 'lines', 'captions', 'subtitles', default=[])
            if not lines:
                raw = _find(d, 'text', 'content', 'vtt', default=None)
                if raw:
                    return await ctx.reply(f'**Transcript:**\n```\n{str(raw)[:1900]}\n```')
                return await ctx.reply('No transcript available for this video.')
            text = '\n'.join(
                _find(line, 'text', 'content', 'caption', default='') if isinstance(line, dict) else str(line)
                for line in lines[:50]
            )
            e = discord.Embed(title='TikTok Transcript', url=url, color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.description = str(text)[:4000]
            return await reply_embed(ctx, e)

        elif sub == 'trending':
            region = parts[1].upper() if len(parts) > 1 else 'US'
            data = await _get(s, '/v1/tiktok/trending', region=region)
            if not data.get('success'):
                return await ctx.reply(f'Failed to fetch trending.\n`{data.get("error", "Unknown error")}`')
            d = data.get('data') or {}
            videos = _find(d, 'videos', 'posts', 'items', 'data', default=[])
            if not videos:
                return await ctx.reply('No trending videos found.')
            e = discord.Embed(title=f'TikTok Trending ({region})', color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            for v in videos[:6]:
                desc = _find(v, 'desc', 'description', 'title', 'caption', default='No description')
                stats = _find(v, 'stats', 'statistics', 'stat', default={})
                plays = _find(stats, 'playCount', 'play_count', 'views', default=0)
                likes = _find(stats, 'diggCount', 'like_count', 'likes', default=0)
                e.add_field(name=str(desc)[:80], value=f'👁 {_fmt(plays)} | ❤️ {_fmt(likes)}', inline=False)
            return await reply_embed(ctx, e)

        else:
            e = discord.Embed(title='TikTok Commands', color=0xfdbbf5)
            e.add_field(name='`;tiktok profile <username>`', value='User profile', inline=False)
            e.add_field(name='`;tiktok posts <username>`', value='Recent posts', inline=False)
            e.add_field(name='`;tiktok video <url>`', value='Video details', inline=False)
            e.add_field(name='`;tiktok comments <url>`', value='Video comments', inline=False)
            e.add_field(name='`;tiktok transcript <url>`', value='Video transcript', inline=False)
            e.add_field(name='`;tiktok trending [region]`', value='Trending feed (default: US)', inline=False)
            return await reply_embed(ctx, e)

def setup(bot):
    from discord.ext import commands
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    @commands.guild_only()
    async def _cmd(ctx, *, args: str = None):
        await execute(ctx, args=args)
