import discord
import random

name = 'dice'
aliases = ['roll']
description = 'Roll a dice. Usage: ;dice [sides]'

async def execute(ctx, sides: str = '6'):
    try:
        sides = max(2, int(sides))
    except ValueError:
        sides = 6
    await ctx.reply(f'🎲 You rolled **{random.randint(1, sides)}** (d{sides}).')
