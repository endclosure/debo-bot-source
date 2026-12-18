import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'terms'
ALIASES = ['tos']
DESCRIPTION = 'Shows ToS/Terms of service about the bot'

async def execute(ctx, *args):
    return await ctx.reply('Terms can be configured by the bot owner for this deployment.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
