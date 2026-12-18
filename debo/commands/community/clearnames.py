import json
import os
import discord
from discord.ext import commands

NAME = 'clearnames'
ALIASES = ['clearnamehistory', 'clearuh']
DESCRIPTION = 'Reset your name history'


def _get_data_path():
    candidates = [
        os.path.join(os.path.dirname(__file__), '../../json/names-data.json'),
        os.path.join(os.path.dirname(__file__), '../json/names-data.json'),
        './json/names-data.json',
        './purify in python/json/names-data.json',
    ]
    for p in candidates:
        if os.path.exists(p):
            return os.path.abspath(p)
    return os.path.abspath(candidates[0])


def _get_embed_color(guild=None) -> int:
    guild_id = str(guild.id) if guild else None
    ec_candidates = [
        os.path.join(os.path.dirname(__file__), '../../json/embed-color-data.json'),
        os.path.join(os.path.dirname(__file__), '../json/embed-color-data.json'),
        './json/embed-color-data.json',
        './purify in python/json/embed-color-data.json',
    ]
    for p in ec_candidates:
        if os.path.exists(p):
            try:
                with open(p, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                hex_color = data.get(guild_id) or data.get('guilds', {}).get(guild_id)
                if hex_color:
                    return int(hex_color.lstrip('#'), 16)
            except Exception:
                pass
    return 0xfdbbf5


async def execute(ctx, *args, **kwargs):
    user_id = str(ctx.author.id)
    path = _get_data_path()
    color = _get_embed_color(getattr(ctx, 'guild', None))

    data = {}
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception:
            data = {}

    entry = data.get(user_id)
    has_history = bool(
        entry and (
            entry.get('usernames') or
            entry.get('displayNames') or
            entry.get('nicknames')
        )
    )

    if has_history:
        data[user_id]['usernames'] = []
        data[user_id]['displayNames'] = []
        data[user_id]['nicknames'] = []
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

        embed = discord.Embed(
            description="Your name history has been cleared.",
            color=color
        )
        return await ctx.reply(embed=embed)
    else:
        embed = discord.Embed(
            description="You have no name history to clear.",
            color=color
        )
        return await ctx.reply(embed=embed)


async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx):
        await execute(ctx)
