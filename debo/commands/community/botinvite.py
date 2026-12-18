import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'getbotinvite'
ALIASES = []
DESCRIPTION = 'Gets the invite link with administrator permission of a bot'

async def execute(ctx, *args):
    app=ctx.bot.user.id
    return await ctx.reply(f'https://discord.com/oauth2/authorize?client_id={app}&permissions=8&scope=bot%20applications.commands')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
