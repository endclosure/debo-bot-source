import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'hangman'
ALIASES = []
DESCRIPTION = 'Play hangman'

async def execute(ctx, *args):
    words=['python','discord','command','server']; word=random.choice(words); masked=' '.join('_' for _ in word)
    return await ctx.reply(f'🎯 **Hangman**\nWord: `{masked}`\nGame word: `{word}`')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
