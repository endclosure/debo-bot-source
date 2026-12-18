import discord
import random

name = 'rps'
aliases = ['rockpaperscissors']
description = 'Play Rock Paper Scissors'

WINS = {('rock', 'scissors'), ('paper', 'rock'), ('scissors', 'paper')}

async def execute(ctx, choice: str = ''):
    choice = choice.lower()
    if choice not in ('rock', 'paper', 'scissors'):
        return await ctx.reply('Usage: `;rps rock|paper|scissors`')
    bot_choice = random.choice(['rock', 'paper', 'scissors'])
    if choice == bot_choice:
        result = 'TIE'
    elif (choice, bot_choice) in WINS:
        result = 'WIN'
    else:
        result = 'LOSS'
    embed = discord.Embed(
        description=f'You: **{choice}**\nMe: **{bot_choice}**\n\n**{result}**',
        color=0xfdbbf5
    )
    await ctx.reply(embed=embed)
