import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'badge'
ALIASES = []
DESCRIPTION = 'Reward members for setting the guild tag in their status'

async def execute(ctx, *args):
    user=ctx.message.mentions[0] if ctx.message.mentions else ctx.author
    badges=', '.join([f.name for f in user.public_flags.all()]) or 'None'
    return await ctx.reply(f'**{user.display_name}** badges: {badges}')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
