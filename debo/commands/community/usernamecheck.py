import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'usernamecheck'
ALIASES = ['username']
DESCRIPTION = 'Check if a Discord username is available'

async def execute(ctx, *args):
    name=' '.join(args)
    if not name: return await ctx.reply('Usage: `;usernamecheck <username>`')
    ok=bool(re.fullmatch(r'[A-Za-z0-9_.-]{3,32}',name))
    return await ctx.reply(f'Username `{name}` is **{"valid" if ok else "invalid"}**.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
