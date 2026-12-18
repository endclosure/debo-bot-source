import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'prefix'
ALIASES = []
DESCRIPTION = 'View or manage command prefix'

def _load(): 
    import json, os
    return json.load(open('./json/prefix-data.json')) if os.path.exists('./json/prefix-data.json') else {'guilds': {}, 'users': {}}

def _save(data):
    import json
    with open('./json/prefix-data.json', 'w') as f:
        json.dump(data, f, indent=2)

async def execute(ctx, *args):
    data = _load()
    guild_id = str(ctx.guild.id) if ctx.guild else None
    if not args:
        current = data.get('guilds', {}).get(guild_id, ';')
        return await ctx.reply(f'Current prefix: `{current}`')
    new_prefix = args[0]
    data.setdefault('guilds', {})[guild_id] = new_prefix
    _save(data)
    return await ctx.reply(f'Prefix set to `{new_prefix}`.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
