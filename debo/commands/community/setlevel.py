import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'setlevel'
ALIASES = []
DESCRIPTION = 'Set a user'

async def execute(ctx, *args):
    if not ctx.message.mentions: return await ctx.reply('Usage: `;setlevel @user <level>`')
    try: level=max(0,int(args[-1]))
    except: return await ctx.reply('Level must be a number.')
    user=ctx.message.mentions[0]; store=getattr(ctx.bot,'_levels',{})
    store[(ctx.guild.id,user.id)]=level; ctx.bot._levels=store
    return await ctx.reply(f'Set **{user.display_name}** to level **{level}**.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
