import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'updates'
ALIASES = []
DESCRIPTION = 'View the latest updates to the bot'

async def execute(ctx, *args):
    return await ctx.reply('Updates are posted by the bot owner or configured update feed.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
