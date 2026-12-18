import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'invitelink'
ALIASES = []
DESCRIPTION = 'Check if a Discord invite link is valid'

async def execute(ctx, *args):
    return await ctx.reply(f'https://discord.gg/{ctx.guild.vanity_url_code}' if ctx.guild.vanity_url_code else 'This server does not have a vanity invite.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
