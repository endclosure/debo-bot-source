import json
import os

DATA_FILE = './json/autorole-data.json'

def load():
    return json.load(open(DATA_FILE)) if os.path.exists(DATA_FILE) else {}

def save(d):
    with open(DATA_FILE, 'w') as f:
        json.dump(d, f, indent=2)

name = 'autorole'
description = 'Manage autorole settings'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.author.guild_permissions.manage_roles:
        return await message.reply('You need Manage Roles permission.')
    data = load()
    gid = str(message.guild.id)
    if gid not in data:
        data[gid] = {'enabled': False, 'roleId': None}
    sub = parts[0].lower() if parts else None
    if sub == 'enable':
        data[gid]['enabled'] = True
        save(data)
        return await message.reply('Autorole enabled!')
    if sub == 'disable':
        data[gid]['enabled'] = False
        save(data)
        return await message.reply('Autorole disabled!')
    if sub == 'set':
        role = message.role_mentions[0] if message.role_mentions else None
        if not role and len(parts) > 1:
            role = message.guild.get_role(int(parts[1])) if parts[1].isdigit() else discord.utils.find(lambda r: r.name.lower() == ' '.join(parts[1:]).lower(), message.guild.roles)
        if not role:
            return await message.reply('Role not found.')
        if role.position >= message.guild.me.top_role.position:
            return await message.reply('That role is higher than my highest role.')
        data[gid]['roleId'] = str(role.id)
        save(data)
        return await message.reply(f'Autorole set to {role.mention}!')
    await message.reply('Usage: `;autorole <enable|disable|set> [role]`')

import discord
