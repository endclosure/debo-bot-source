import discord
import random

name = 'ship'
aliases = []
description = 'Ship two users together'

async def execute(ctx, member1: discord.Member = None, member2: discord.Member = None):
    a = member1 or ctx.author
    b = member2 or ctx.author
    score = random.randint(0, 100)
    embed = discord.Embed(
        description=f'{a.mention} + {b.mention} = **{score}%**',
        color=0xfdbbf5
    )
    embed.set_author(name='💗 Compatibility')
    await ctx.reply(embed=embed)
