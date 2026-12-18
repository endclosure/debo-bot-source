import io
import discord
import importlib.util, os
_spec = importlib.util.spec_from_file_location('card_renderer', os.path.join(os.path.dirname(__file__), 'card_renderer.py'))
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
render_userinfo_card = _mod.render_userinfo_card

name = 'userinfo'
aliases = ['ui', 'whois']
description = 'Get information about a user'

DISCORD_BADGE_URLS = {
    'staff':                  'https://cdn.discordapp.com/badge-icons/5e74e9b61934fc1f67c65515d1f7e60d.png',
    'partner':                'https://cdn.discordapp.com/badge-icons/3f9748e53446a137a052f3454e2de41e.png',
    'hypesquad':              'https://cdn.discordapp.com/badge-icons/bf01d1073931f921909045f3a39fd264.png',
    'bug_hunter':             'https://cdn.discordapp.com/badge-icons/2717692c7dca7289b35297368a940dd0.png',
    'hypesquad_bravery':      'https://cdn.discordapp.com/badge-icons/8a88d63823d8a71cd5e390baa45efa02.png',
    'hypesquad_brilliance':   'https://cdn.discordapp.com/badge-icons/011940fd013082d99d0ae2462e2d6440.png',
    'hypesquad_balance':      'https://cdn.discordapp.com/badge-icons/3aa41de486fa12454c3761e8e223442e.png',
    'early_supporter':        'https://cdn.discordapp.com/badge-icons/7060786766c9c840eb3019e725d2b358.png',
    'bug_hunter_level_2':     'https://cdn.discordapp.com/badge-icons/848f79194d4be5ff5f81505cbd0ce1e6.png',
    'verified_bot_developer': 'https://cdn.discordapp.com/badge-icons/6df5892e0f35b051f8b61eace34f4967.png',
    'active_developer':       'https://cdn.discordapp.com/badge-icons/6bdc42827a38498929a4920da12695d9.png',
}


def _get_badge_urls(user: discord.User) -> list:
    flags = user.public_flags
    urls = [url for flag, url in DISCORD_BADGE_URLS.items() if getattr(flags, flag, False)]
    if getattr(user, 'premium_type', None) and user.premium_type != discord.PremiumType.none:
        urls.append('https://cdn.discordapp.com/badge-icons/2ba85e8026a8614b640c2837bcdfe21b.png')
    return urls


def _get_guild_tag(member: discord.Member) -> dict | None:
    primary = getattr(member, 'primary_guild', None) or getattr(member, 'primaryGuild', None)
    if not primary:
        return None
    tag = getattr(primary, 'tag', None)
    if not tag:
        return None
    icon_url = None
    try:
        if callable(getattr(member, 'guild_tag_badge_url', None)):
            icon_url = member.guild_tag_badge_url(size=64)
        elif callable(getattr(member, 'guildTagBadgeURL', None)):
            icon_url = member.guildTagBadgeURL(size=64)
    except Exception:
        pass
    return {'tag': tag, 'icon_url': icon_url}


async def execute(ctx, member: discord.Member = None):
    target = member or ctx.author
    try:
        user = await ctx.bot.fetch_user(target.id)
    except Exception:
        user = target

    banner_url = user.banner.url if getattr(user, 'banner', None) else None
    accent_hex = str(user.accent_color) if getattr(user, 'accent_color', None) else None
    avatar_url = target.display_avatar.replace(format='png', size=256).url
    badge_urls = _get_badge_urls(user)
    guild_tag = _get_guild_tag(target)

    async with ctx.typing():
        img_bytes = await render_userinfo_card(
            avatar_url=avatar_url,
            banner_url=banner_url,
            display_name=target.display_name,
            username=target.name,
            badge_urls=badge_urls,
            accent_hex=accent_hex,
            guild_tag=guild_tag,
        )

    roles = [r.mention for r in target.roles if r != ctx.guild.default_role]
    embed = discord.Embed(color=user.accent_color or 0xfdbbf5)
    embed.add_field(name='ID', value=str(target.id), inline=True)
    embed.add_field(name='Created', value=discord.utils.format_dt(user.created_at, 'R'), inline=True)
    embed.add_field(name='Joined', value=discord.utils.format_dt(target.joined_at, 'R') if target.joined_at else 'N/A', inline=True)
    if roles:
        embed.add_field(name=f'Roles ({len(roles)})', value=' '.join(roles[:10]), inline=False)
    embed.set_image(url='attachment://userinfo.png')

    await ctx.reply(embed=embed, file=discord.File(io.BytesIO(img_bytes), filename='userinfo.png'))
