import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'remindme'
ALIASES = ['remind']
DESCRIPTION = 'Set a reminder'

async def execute(ctx, *args):
    if len(args)<2: return await ctx.reply('Usage: `;remindme <seconds> <message>`')
    try: seconds=max(1,int(args[0]))
    except: return await ctx.reply('First argument must be seconds.')
    text=' '.join(args[1:]); await ctx.reply(f'⏰ Reminder set for {seconds} seconds.')
    async def remind():
        await asyncio.sleep(seconds)
        try: await ctx.send(f'{ctx.author.mention} ⏰ Reminder: {text}')
        except Exception: pass
    asyncio.create_task(remind())

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
