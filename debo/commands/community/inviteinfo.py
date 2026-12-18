import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'inviteinfo'
ALIASES = []
DESCRIPTION = 'View basic invite code information'

async def execute(ctx, *args):
    if not args: return await ctx.reply('Usage: `;inviteinfo <invite code>`')
    try:
        invite=await ctx.bot.fetch_invite(args[0]); return await ctx.reply(f'**{invite.guild.name if invite.guild else "Unknown"}**: uses: **{invite.uses}**')
    except Exception: return await ctx.reply('Invalid or expired invite.')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
