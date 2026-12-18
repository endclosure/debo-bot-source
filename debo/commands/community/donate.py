import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'donate'
ALIASES = []
DESCRIPTION = 'Donate to the bot'

async def execute(ctx, *args):
    return await ctx.reply('Thank you for supporting the project! Donation links can be configured by the bot owner.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
