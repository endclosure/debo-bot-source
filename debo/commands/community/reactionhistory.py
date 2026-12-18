import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'reactionhistory'
ALIASES = []
DESCRIPTION = 'See logged reactions for a message'

async def execute(ctx, *args):
    return await ctx.reply('Reaction history is event-based and is recorded by the Python bot runtime when enabled.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
