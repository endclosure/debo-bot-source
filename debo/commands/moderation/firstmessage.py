import discord
import json
import os

FILE = './json/firstmessage-data.json'

def load():
    return json.load(open(FILE)) if os.path.exists(FILE) else {}

def save(d):
    with open(FILE, 'w') as f:
        json.dump(d, f, indent=2)

name = 'firstmessage'
aliases = ['fm', 'firstmsg']
description = 'Set the first message sent when a channel is nuked.'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.guild:
        return await message.reply('Server only!')
    if not message.author.guild_permissions.manage_channels:
        return await message.reply('You need Manage Channels permission!')
    data = load()
    gid = str(message.guild.id)
    if gid not in data:
        data[gid] = {}
    text = ' '.join(parts).strip()
    if not text or text.lower() == 'off':
        data[gid].pop(str(message.channel.id), None)
        save(data)
        return await message.reply('First message removed for this channel.')
    data[gid][str(message.channel.id)] = text
    save(data)
    embed = discord.Embed(title='First Message Set', description=f'When **#{message.channel.name}** is recreated after a nuke, I will send:\n\n> {text}', color=0xfdbbf5)
    embed.set_footer(text='Use ;firstmessage off to remove')
    await message.reply(embed=embed)
