import discord
import json
import os

DATA_FILE = './json/warnings-data.json'

name = 'warnings'
aliases = ['warns']
description = 'View warnings for a user'


def load():
    return json.load(open(DATA_FILE)) if os.path.exists(DATA_FILE) else {}


async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.author.guild_permissions.moderate_members:
        return await message.reply('You need Moderate Members permission!')
    user = message.mentions[0] if message.mentions else None
    if not user and args:
        try:
            user = await bot.fetch_user(int(parts[0]))
        except Exception:
            user = None
    if not user:
        return await message.reply('Please mention a valid user!')
    data = load()
    warns = data.get(str(user.id), [])
    if not warns:
        return await message.reply(f'{user} has no warnings.')
    embed = discord.Embed(title=f'Warnings for {user}', color=0xfdbbf5)
    embed.set_thumbnail(url=user.display_avatar.url)
    for i, w in enumerate(warns):
        embed.add_field(name=f'Warning #{i + 1}', value=f'**Reason:** {w["reason"]}\n**Moderator:** {w["moderator"]}\n**Date:** {w["date"]}', inline=False)
    embed.set_footer(text=f'Total: {len(warns)} warnings')
    await message.reply(embed=embed)
