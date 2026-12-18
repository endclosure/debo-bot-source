import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'language'
ALIASES = ['lang']
DESCRIPTION = 'Set your default translate language'

async def execute(ctx, *args):
    store=getattr(ctx.bot,'_languages',{})
    if not args: return await ctx.reply(f'Language: **{store.get(ctx.guild.id,"en")}**')
    store[ctx.guild.id]=args[0].lower(); ctx.bot._languages=store
    return await ctx.reply(f'Language set to **{store[ctx.guild.id]}**.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
