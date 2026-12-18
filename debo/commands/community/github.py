import discord, aiohttp
from urllib.parse import urlparse, quote

NAME = 'github'
ALIASES = ['gh']
DESCRIPTION = 'Gets information about a GitHub user'

async def execute(ctx, username=None, profile=None):
    
    if username and username.lower() == 'user':
        username = profile
    elif profile:
        username = f'{username} {profile}'
    if not username:
        return await ctx.reply('Usage: `;gh <username>` or `;gh user <username>`')
    username = username.strip().strip('<>')
    if username.startswith('@'):
        username = username[1:]
    if 'github.com' in username.lower():
        parsed = urlparse(username if '://' in username else f'https://{username}')
        if parsed.netloc.lower().split(':')[0] not in ('github.com', 'www.github.com'):
            return await ctx.reply('Please provide a GitHub username or a github.com profile URL.')
        username = parsed.path.strip('/').split('/')[0]
    username = username.strip()
    if not username or '/' in username or '?' in username or '#' in username:
        return await ctx.reply('Please provide a GitHub username or a github.com profile URL.')
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False)) as s:
        async with s.get(f'https://api.github.com/users/{quote(username, safe="")}') as r:
            if r.status == 404:
                return await ctx.reply('User not found.')
            if r.status != 200:
                return await ctx.reply('Failed to fetch GitHub data.')
            data = await r.json()
    title = data['login']
    details = f"**Name:** {data.get('name') or 'Not set'}\n" + (
        f"**Username:** {data['login']}\n"
        f"**Public repos:** {data.get('public_repos', 0)}\n"
        f"**Followers:** {data.get('followers', 0)}\n"
        f"**Following:** {data.get('following', 0)}"
    )
    if data.get('location'):
        details += f"\n**Location:** {data['location']}"

    container = discord.ui.Container(accent_color=0xfdbbf5)
    container.add_item(discord.ui.Section(
        discord.ui.TextDisplay(f"## [{title}]({data['html_url']})\n{details}"),
        accessory=discord.ui.Thumbnail(media=data['avatar_url']),
    ))
    if data.get('bio'):
        container.add_item(discord.ui.Separator())
        container.add_item(discord.ui.TextDisplay(f"**Bio**\n{data['bio']}"))

    class GitHubView(discord.ui.LayoutView):
        pass

    view = GitHubView()
    view.add_item(container)
    await ctx.reply(view=view)

async def setup(bot):
    from discord.ext import commands
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    @commands.guild_only()
    async def _command(ctx, username: str = None, profile: str = None):
        await execute(ctx, username, profile)
