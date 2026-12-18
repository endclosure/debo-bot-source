import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'guildnames'
ALIASES = []
DESCRIPTION = 'View a server\\\\'

async def execute(ctx, *args):
    return await ctx.reply(f'Current server name: **{ctx.guild.name}**')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
