import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'joinage'
ALIASES = ['accage']
DESCRIPTION = 'Check how long a member has been in the server'

async def execute(ctx, *args):
    user=ctx.message.mentions[0] if ctx.message.mentions else ctx.author; member=ctx.guild.get_member(user.id)
    if not member or not member.joined_at: return await ctx.reply('Unable to determine join age.')
    delta=datetime.now(timezone.utc)-member.joined_at
    return await ctx.reply(f'**{user.display_name}** joined **{delta.days} days** ago.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
