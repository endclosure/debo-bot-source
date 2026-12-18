import asyncio
import random
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'blackjack'
ALIASES = ['bj']
DESCRIPTION = 'Play blackjack'

async def execute(ctx, *args):
    cards=[random.randint(1,11),random.randint(1,11)]; dealer=[random.randint(1,11),random.randint(1,11)]
    while sum(dealer)<17: dealer.append(random.randint(1,11))
    us,ds=sum(cards),sum(dealer); result='Tie!' if us==ds else ('You won!' if us<=21 and (ds>21 or us>ds) else 'Dealer won!')
    return await ctx.reply(embed=discord.Embed(title='🃏 Blackjack',description=f'You: **{us}**\nDealer: **{ds}**\n\n{result}',color=0xFDBBF5))

async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))
