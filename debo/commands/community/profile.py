import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'profile'
ALIASES = ['prof']
DESCRIPTION = 'View a member\\\\'

async def execute(ctx, *args):
    user=ctx.message.mentions[0] if ctx.message.mentions else ctx.author
    e=discord.Embed(title=f'{user.display_name}: Profile',color=0xFDBBF5); e.set_thumbnail(url=user.display_avatar.url); e.add_field(name='User ID',value=str(user.id))
    return await ctx.reply(embed=e)

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
