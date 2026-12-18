import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'webhook'
ALIASES = []
DESCRIPTION = 'Set up and manage webhooks in your server'

async def execute(ctx, *args):
    return await ctx.reply('Webhook management is available through Discord channel webhooks; provide a subcommand such as create/list/delete.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
