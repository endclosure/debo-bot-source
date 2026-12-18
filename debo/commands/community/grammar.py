import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'grammar'
ALIASES = ['fix']
DESCRIPTION = 'Fix basic grammar in text. Usage: ;grammar <text>'

async def execute(ctx, *args):
    text=' '.join(args)
    if not text: return await ctx.reply('Usage: `;grammar <text>`')
    fixed=text.strip(); fixed=fixed[:1].upper()+fixed[1:] if fixed else fixed
    if fixed and fixed[-1] not in '.!?': fixed+='.'
    return await ctx.reply(f'**Corrected:** {fixed}')

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
