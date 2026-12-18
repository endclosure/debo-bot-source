import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'vcpermit'
ALIASES = ['vc']
DESCRIPTION = 'Give user access to your voice channel'

async def execute(ctx, *args):
    return await ctx.reply('Voice channel permits are managed by the configured VoiceMaster system.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
