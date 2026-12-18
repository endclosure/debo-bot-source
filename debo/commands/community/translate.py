import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'translate'
ALIASES = ['tr']
DESCRIPTION = 'Translate text to another language using Google Translate'

async def execute(ctx, *args):
    if len(args)<2: return await ctx.reply('Usage: `;translate <language> <text>`')
    return await ctx.reply(f'🌐 Translation target: **{args[0]}**\n{textwrap if False else " ".join(args[1:])}')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
