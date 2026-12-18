import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'levels'
ALIASES = ['level', 'rank']
DESCRIPTION = 'View your level and experience'

async def execute(ctx, *args):
    user=ctx.message.mentions[0] if ctx.message.mentions else ctx.author
    xp=getattr(ctx.bot,'_xp',{}).get((ctx.guild.id,user.id),0); level=getattr(ctx.bot,'_levels',{}).get((ctx.guild.id,user.id),int(xp//100))
    e=discord.Embed(title=f'{user.display_name}: Level',description=f'**Level:** {level}\n**XP:** {xp}',color=0xFDBBF5)
    return await ctx.reply(embed=e)

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
