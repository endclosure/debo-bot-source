import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'counter'
ALIASES = []
DESCRIPTION = 'Set up a counting channel'

async def execute(ctx, *args):
    key=(ctx.guild.id,'counter'); store=getattr(ctx.bot,'_counters',{}); store[key]=store.get(key,0)+1; ctx.bot._counters=store
    return await ctx.reply(f'🔢 Counter: **{store[key]}**')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
