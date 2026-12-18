import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'poll'
ALIASES = []
DESCRIPTION = 'Create a short poll'

async def execute(ctx, *args):
    text = ' '.join(args)
    return await ctx.reply(f'`{NAME}` is available. {DESCRIPTION}')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
