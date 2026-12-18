import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'marry'
ALIASES = []
DESCRIPTION = 'Propose to a user'

async def execute(ctx, *args):
    if not ctx.message.mentions: return await ctx.reply('Usage: `;marry @user`')
    partner=ctx.message.mentions[0]; store=getattr(ctx.bot,'_marriages',{}); store[ctx.author.id]=partner.id; store[partner.id]=ctx.author.id; ctx.bot._marriages=store
    return await ctx.reply(f'💍 **{ctx.author.display_name}** is now married to **{partner.display_name}**!')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
