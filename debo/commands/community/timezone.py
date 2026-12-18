import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'timezone'
ALIASES = ['tz']
DESCRIPTION = 'Set or view your timezone'

async def execute(ctx, *args):
    store=getattr(ctx.bot,'_timezones',{})
    if not args: return await ctx.reply(f'Your timezone: **{store.get(ctx.author.id,"not set")}**')
    store[ctx.author.id]=' '.join(args); ctx.bot._timezones=store
    return await ctx.reply(f'Timezone set to **{store[ctx.author.id]}**.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
