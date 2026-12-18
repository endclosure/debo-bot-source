import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'invites'
ALIASES = []
DESCRIPTION = 'Invite tracking system'

async def execute(ctx, *args):
    return await ctx.reply('Invite tracking is enabled through the bot event system; use this command with a configured invite tracker.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
