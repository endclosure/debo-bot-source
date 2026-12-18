import discord, aiohttp, json
from commands.socials.components import reply_embed
from datetime import datetime, timezone

with open('./config.json') as f:
    _cfg = json.load(f)
API_KEY = _cfg.get('nerveApiKey', '')
BASE = 'https://api.nerve.wtf'
HEADERS = {'x-api-key': API_KEY}

NAME = 'instagram'
ALIASES = ['ig']
DESCRIPTION = 'Instagram profile, posts, reels, and post details'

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
        if sub == 'profile' and len(parts) >= 2:
            username = parts[1].lstrip('@')
            data = await _get(s, '/v1/instagram/profile', username=username)
            if not data.get('success'):
                return await ctx.reply(f'User not found: `{username}`\n`{_err(data)}`')
            d = data.get('data') or {}
            full_name = _f(d, 'full_name', 'fullName', 'name', default=username)
            uname = _f(d, 'username', 'user_name', default=username)
            followers = _f(d, 'follower_count', 'followers', 'followerCount', 'edge_followed_by', default=0)
            following = _f(d, 'following_count', 'following', 'followingCount', 'edge_follow', default=0)
            posts = _f(d, 'media_count', 'post_count', 'mediaCount', 'edge_owner_to_timeline_media', default=0)
            verified = _f(d, 'is_verified', 'verified', 'isVerified', default=False)
            bio = _f(d, 'biography', 'bio', 'description', default='')
            avatar = _f(d, 'profile_pic_url', 'profile_picture', 'avatar', 'profile_pic_url_hd', default=None)
            e = discord.Embed(title=full_name, url=f'https://www.instagram.com/{username}/', color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.add_field(name='Username', value=f'@{uname}', inline=True)
            e.add_field(name='Followers', value=_fmt(followers), inline=True)
            e.add_field(name='Following', value=_fmt(following), inline=True)
            e.add_field(name='Posts', value=_fmt(posts), inline=True)
            e.add_field(name='Verified', value='✅' if verified else '❌', inline=True)
            if bio:
                e.add_field(name='Bio', value=str(bio)[:500], inline=False)
            if avatar:
                e.set_thumbnail(url=avatar)
            return await reply_embed(ctx, e)

        elif sub == 'posts' and len(parts) >= 2:
            username = parts[1].lstrip('@')
            data = await _get(s, '/v1/instagram/posts', username=username)
            if not data.get('success'):
                return await ctx.reply(f'Failed: `{_err(data)}`')
            d = data.get('data') or {}
            items = _f(d, 'posts', 'items', 'data', 'media', default=[])
            if not items:
                return await ctx.reply(f'No posts found for `{username}`')
            e = discord.Embed(title=f"@{username}'s Posts", color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            for p in items[:6]:
                caption = _f(p, 'caption', 'text', 'description', default='No caption')
                if isinstance(caption, dict):
                    caption = _f(caption, 'text', 'content', default='No caption')
                likes = _f(p, 'like_count', 'likes', 'likeCount', default=0)
                comments = _f(p, 'comment_count', 'comments', 'commentCount', default=0)
                e.add_field(name=str(caption)[:80], value=f'❤️ {_fmt(likes)} | 💬 {_fmt(comments)}', inline=False)
            return await reply_embed(ctx, e)

        elif sub == 'reels' and len(parts) >= 2:
            username = parts[1].lstrip('@')
            data = await _get(s, '/v1/instagram/reels', username=username)
            if not data.get('success'):
                return await ctx.reply(f'Failed: `{_err(data)}`')
            d = data.get('data') or {}
            items = _f(d, 'reels', 'items', 'data', 'media', default=[])
            if not items:
                return await ctx.reply(f'No reels found for `{username}`')
            e = discord.Embed(title=f"@{username}'s Reels", color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            for r in items[:6]:
                caption = _f(r, 'caption', 'text', 'description', default='No caption')
                if isinstance(caption, dict):
                    caption = _f(caption, 'text', 'content', default='No caption')
                views = _f(r, 'view_count', 'views', 'viewCount', 'play_count', default=0)
                likes = _f(r, 'like_count', 'likes', 'likeCount', default=0)
                e.add_field(name=str(caption)[:80], value=f'👁 {_fmt(views)} | ❤️ {_fmt(likes)}', inline=False)
            return await reply_embed(ctx, e)

        elif sub == 'post' and len(parts) >= 2:
            url = parts[1]
            data = await _get(s, '/v1/instagram/post', url=url)
            if not data.get('success'):
                return await ctx.reply(f'Failed: `{_err(data)}`')
            d = data.get('data') or {}
            caption = _f(d, 'caption', 'text', 'description', default='Instagram Post')
            if isinstance(caption, dict):
                caption = _f(caption, 'text', 'content', default='Instagram Post')
            likes = _f(d, 'like_count', 'likes', 'likeCount', default=0)
            comments = _f(d, 'comment_count', 'comments', 'commentCount', default=0)
            owner = _f(d, 'owner', 'user', 'author', default={})
            author_name = _f(owner, 'username', 'name', default=None) if isinstance(owner, dict) else None
            image = _f(d, 'thumbnail_url', 'display_url', 'image_url', 'thumbnail', default=None)
            e = discord.Embed(title=str(caption)[:256], url=url, color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.add_field(name='Likes', value=_fmt(likes), inline=True)
            e.add_field(name='Comments', value=_fmt(comments), inline=True)
            if author_name:
                e.add_field(name='Author', value=f'@{author_name}', inline=True)
            if image:
                e.set_image(url=image)
            return await reply_embed(ctx, e)

        else:
            e = discord.Embed(title='Instagram Commands', color=0xfdbbf5)
            e.add_field(name='`;instagram profile <username>`', value='User profile', inline=False)
            e.add_field(name='`;instagram posts <username>`', value='Recent posts', inline=False)
            e.add_field(name='`;instagram reels <username>`', value='Recent reels', inline=False)
            e.add_field(name='`;instagram post <url>`', value='Post/reel details', inline=False)
            return await reply_embed(ctx, e)

def setup(bot):
    from discord.ext import commands
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    @commands.guild_only()
    async def _cmd(ctx, *, args: str = None):
        await execute(ctx, args=args)
