import discord, aiohttp, json
from commands.socials.components import reply_embed
from datetime import datetime, timezone

with open('./config.json') as f:
    _cfg = json.load(f)
API_KEY = _cfg.get('nerveApiKey', '')
BASE = 'https://api.nerve.wtf'
HEADERS = {'x-api-key': API_KEY}

NAME = 'twitter'
ALIASES = ['x', 'tw']
DESCRIPTION = 'Twitter/X profile and tweets'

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
            handle = parts[1].lstrip('@')
            data = await _get(s, '/v1/twitter/profile', handle=handle)
            if not data.get('success'):
                return await ctx.reply(f'User not found: `{handle}`\n`{_err(data)}`')
            d = data.get('data') or {}
            name = _f(d, 'name', 'display_name', 'displayName', default=handle)
            uname = _f(d, 'username', 'screen_name', 'screenName', 'handle', default=handle)
            followers = _f(d, 'followers_count', 'followers', 'followerCount', default=0)
            following = _f(d, 'friends_count', 'following', 'followingCount', 'following_count', default=0)
            tweets = _f(d, 'statuses_count', 'tweet_count', 'tweetCount', 'tweets_count', default=0)
            verified = _f(d, 'verified', 'is_verified', 'is_blue_verified', 'isVerified', default=False)
            bio = _f(d, 'description', 'bio', 'summary', default='')
            avatar = _f(d, 'profile_image_url_https', 'profile_image_url', 'avatar', 'profile_pic', default=None)
            e = discord.Embed(title=name, url=f'https://x.com/{uname}', color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.add_field(name='Handle', value=f'@{uname}', inline=True)
            e.add_field(name='Followers', value=_fmt(followers), inline=True)
            e.add_field(name='Following', value=_fmt(following), inline=True)
            e.add_field(name='Tweets', value=_fmt(tweets), inline=True)
            e.add_field(name='Verified', value='✅' if verified else '❌', inline=True)
            if bio:
                e.add_field(name='Bio', value=str(bio)[:500], inline=False)
            if avatar:
                e.set_thumbnail(url=str(avatar).replace('_normal', ''))
            return await reply_embed(ctx, e)

        elif sub == 'tweets' and len(parts) >= 2:
            handle = parts[1].lstrip('@')
            data = await _get(s, '/v1/twitter/tweets', handle=handle)
            if not data.get('success'):
                return await ctx.reply(f'Failed: `{_err(data)}`')
            d = data.get('data') or {}
            tweets = _f(d, 'tweets', 'data', 'items', 'results', default=[])
            if not tweets:
                return await ctx.reply(f'No tweets found for `{handle}`')
            e = discord.Embed(title=f"@{handle}'s Tweets", color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            for t in tweets[:5]:
                text = _f(t, 'full_text', 'text', 'content', 'body', default='')
                likes = _f(t, 'favorite_count', 'like_count', 'likes', default=0)
                rts = _f(t, 'retweet_count', 'retweets', 'rt_count', default=0)
                e.add_field(name=str(text)[:200] or 'Tweet', value=f'❤️ {_fmt(likes)} | 🔁 {_fmt(rts)}', inline=False)
            return await reply_embed(ctx, e)

        elif sub == 'tweet' and len(parts) >= 2:
            url = parts[1]
            data = await _get(s, '/v1/twitter/tweet', url=url)
            if not data.get('success'):
                return await ctx.reply(f'Failed: `{_err(data)}`')
            d = data.get('data') or {}
            text = _f(d, 'full_text', 'text', 'content', 'body', default='')
            author = _f(d, 'user', 'author', 'creator', default={})
            author_name = _f(author, 'screen_name', 'username', 'handle', default='unknown') if isinstance(author, dict) else str(author)
            author_avatar = _f(author, 'profile_image_url_https', 'profile_image_url', 'avatar', default='') if isinstance(author, dict) else ''
            likes = _f(d, 'favorite_count', 'like_count', 'likes', default=0)
            rts = _f(d, 'retweet_count', 'retweets', default=0)
            e = discord.Embed(description=str(text)[:500], url=url, color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
            e.set_author(name=f'@{author_name}', icon_url=author_avatar or discord.Embed.Empty)
            e.add_field(name='Likes', value=_fmt(likes), inline=True)
            e.add_field(name='Retweets', value=_fmt(rts), inline=True)
            return await reply_embed(ctx, e)

        else:
            e = discord.Embed(title='Twitter Commands', color=0xfdbbf5)
            e.add_field(name='`;twitter profile <handle>`', value='User profile', inline=False)
            e.add_field(name='`;twitter tweets <handle>`', value='Popular tweets', inline=False)
            e.add_field(name='`;twitter tweet <url>`', value='Tweet details', inline=False)
            return await reply_embed(ctx, e)

def setup(bot):
    from discord.ext import commands
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    @commands.guild_only()
    async def _cmd(ctx, *, args: str = None):
        await execute(ctx, args=args)
