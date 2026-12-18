import discord
import re

name = 'calculator'
aliases = ['calc']
description = 'Perform mathematical calculations'

async def execute(ctx, *, expr: str = ''):
    if not expr:
        return await ctx.reply('Usage: `;calculator 2 + 2`')
    if not re.fullmatch(r'[0-9+\-*/().% \t]+', expr):
        return await ctx.reply('Only basic arithmetic is allowed.')
    try:
        result = eval(expr, {'__builtins__': {}}, {})
    except Exception:
        return await ctx.reply('Invalid expression.')
    await ctx.reply(f'`{expr}` = **{result}**')
