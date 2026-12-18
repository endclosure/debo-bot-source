import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'removexp'
ALIASES = []
DESCRIPTION = 'Remove experience from a user'

async def execute(ctx, *args):
    if not ctx.message.mentions: return await ctx.reply('Usage: `;removexp @user <amount>`')
    try: amount=int(args[-1])
    except: return await ctx.reply('XP amount must be a number.')
    user=ctx.message.mentions[0]; store=getattr(ctx.bot,'_xp',{})
    key=(ctx.guild.id,user.id); store[key]=max(0,store.get(key,0)-amount); ctx.bot._xp=store
    return await ctx.reply(f'Removed **{amount} XP** from **{user.display_name}**.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
