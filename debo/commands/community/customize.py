import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'customize'
ALIASES = []
DESCRIPTION = 'Customize the bot\\\\'

async def execute(ctx, *args):
    return await ctx.reply('Customization settings are stored per server; provide a customization option and value.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
