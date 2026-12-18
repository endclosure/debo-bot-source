import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'levelsenable'
ALIASES = []
DESCRIPTION = 'Enable the leveling system'

async def execute(ctx, *args):
    disabled=getattr(ctx.bot,'_levels_disabled',set()); disabled.discard(ctx.guild.id); ctx.bot._levels_disabled=disabled
    return await ctx.reply('Leveling has been **enabled** for this server.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
