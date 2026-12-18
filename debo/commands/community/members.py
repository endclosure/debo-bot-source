import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'members'
ALIASES = []
DESCRIPTION = 'List the members in this server'

async def execute(ctx, *args):
    humans=sum(not m.bot for m in ctx.guild.members); bots=sum(m.bot for m in ctx.guild.members)
    e=discord.Embed(title='Server Members',color=0xFDBBF5); e.add_field(name='Total',value=str(ctx.guild.member_count)); e.add_field(name='Humans',value=str(humans)); e.add_field(name='Bots',value=str(bots))
    return await ctx.reply(embed=e)

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
