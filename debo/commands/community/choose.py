import discord
import random

name = 'choose'
aliases = ['pick', 'select']
description = 'Give me choices and I will pick for you'

async def execute(ctx, *, options: str = ''):
    if not options:
        return await ctx.reply('Usage: `;choose option1 | option2 | option3`')
    opts = [x.strip() for x in options.split('|') if x.strip()]
    if not opts:
        return await ctx.reply('No valid choices provided.')
    await ctx.reply(f'I choose **{random.choice(opts)}**.')
