import json
import os

FILE = './json/giveaway-blacklist.json'

def load():
    return json.load(open(FILE)) if os.path.exists(FILE) else {}

def save(d):
    with open(FILE, 'w') as f:
        json.dump(d, f, indent=2)

name = 'giveawayblacklist'
aliases = ['gblacklist']
description = 'Blacklist a user from participating in giveaways'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.author.guild_permissions.manage_messages:
        return await message.reply('You need the "Manage Messages" permission!')
    user = message.mentions[0] if message.mentions else None
    if not user:
        return await message.reply('Usage: `;giveawayblacklist @user`')
    data = load()
    gid = str(message.guild.id)
    if gid not in data:
        data[gid] = []
    if str(user.id) in data[gid]:
        return await message.reply('This user is already blacklisted from giveaways!')
    data[gid].append(str(user.id))
    save(data)
    await message.reply(f'{user} has been blacklisted from participating in giveaways.')
