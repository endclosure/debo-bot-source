import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'stickymessage'
ALIASES = []
DESCRIPTION = 'Set up a sticky message in one or multiple channels'

async def execute(ctx, *args):
    text=' '.join(args)
    if not text: return await ctx.reply('Usage: `;stickymessage <message>`')
    store=getattr(ctx.bot,'_sticky_messages',{}); store[ctx.channel.id]=text; ctx.bot._sticky_messages=store
    return await ctx.reply('Sticky message saved for this channel.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
