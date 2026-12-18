import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'ocr'
ALIASES = ['readimage', 'extracttext']
DESCRIPTION = 'Extract text from an image'

async def execute(ctx, *args):
    return await ctx.reply('OCR requires an attached image and an OCR backend configured for this Python deployment.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
