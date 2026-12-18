import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'bots'
ALIASES = []
DESCRIPTION = 'List the bots in this server'

async def execute(ctx, *args):
    bots=[m.mention for m in ctx.guild.members if m.bot]
    return await ctx.reply(embed=discord.Embed(title='Bots',description='\n'.join(bots)[:4000] or 'None',color=0xFDBBF5))

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
