import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'blacktea'
ALIASES = ['wordgame', 'guess3']
DESCRIPTION = 'Find a word with 3 letters! (must need 2 players)'

async def execute(ctx, *args):
    target=ctx.message.mentions[0] if ctx.message.mentions else ctx.author
    return await ctx.reply(f'🧋 **{target.display_name}** gets a mysterious cup of black tea!')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
