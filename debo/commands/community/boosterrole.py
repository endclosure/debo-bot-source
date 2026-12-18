import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'boosterrole'
ALIASES = ['br']
DESCRIPTION = 'Manage your custom booster role'

async def execute(ctx, *args):
    return await ctx.reply('Booster role configuration is managed per server. Provide the role settings to configure it.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
