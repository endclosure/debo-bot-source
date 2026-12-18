import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'support'
ALIASES = []
DESCRIPTION = 'Get the support server link'

async def execute(ctx, *args):
    return await ctx.reply('Need support? Please contact a server administrator or use the configured support server link.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
