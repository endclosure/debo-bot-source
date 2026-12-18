import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'confessions'
ALIASES = ['confession']
DESCRIPTION = 'Anonymous confession system'

async def execute(ctx, *args):
    text=' '.join(args)
    if not text: return await ctx.reply('Usage: `;confessions <message>`')
    return await ctx.reply(embed=discord.Embed(title='Anonymous Confession',description=text,color=0xFDBBF5))

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
