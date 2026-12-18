import discord
import re
import json
import os

DATA_FILE = './json/embed-color-data.json'

name = 'embedcolor'
aliases = ['ec']
description = 'Change the embed color for this server'

def load():
    return json.load(open(DATA_FILE)) if os.path.exists(DATA_FILE) else {}

def save(d):
    with open(DATA_FILE, 'w') as f:
        json.dump(d, f, indent=2)

async def execute(ctx, color: str = ''):
    if not ctx.author.guild_permissions.manage_guild:
        return await ctx.reply('You need Manage Server permission!')
    if not color:
        return await ctx.reply('Usage: `;embedcolor #RRGGBB`')
    value = color.lstrip('#')
    if not re.fullmatch(r'[0-9A-Fa-f]{6}', value):
        return await ctx.reply('Invalid hex color. Use format `#RRGGBB`.')
    data = load()
    data[str(ctx.guild.id)] = value.upper()
    save(data)
    embed = discord.Embed(
        description=f'Embed color set to `#{value.upper()}`.',
        color=int(value, 16)
    )
    await ctx.reply(embed=embed)
