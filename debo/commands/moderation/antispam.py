import discord
import json
import os

DATA_FILE = './json/antispam-data.json'

def load():
    return json.load(open(DATA_FILE)) if os.path.exists(DATA_FILE) else {}

def save(d):
    with open(DATA_FILE, 'w') as f:
        json.dump(d, f, indent=2)

name = 'antispam'
description = 'Configure anti-spam system'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    parts = args.split()
    if not message.author.guild_permissions.administrator:
        return await message.reply('You need Administrator permission!')
    data = load()
    gid = str(message.guild.id)
    if gid not in data:
        data[gid] = {'enabled': False, 'limit': 5, 'whitelisted': []}
    sub = parts[0].lower() if parts else None
    if sub == 'setup':
        limit = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
        if not limit or limit < 2 or limit > 20:
            return await message.reply('Usage: `;antispam setup <2-20>`')
        data[gid]['enabled'] = True
        data[gid]['limit'] = limit
        save(data)
        embed = discord.Embed(title='Anti-Spam Enabled', description=f'Messages will be deleted if a user sends **{limit}** messages within 5 seconds.', color=0xfdbbf5)
        return await message.reply(embed=embed)
    if sub == 'whitelist':
        role_id = parts[1].strip('<@&>') if len(parts) > 1 else None
        if not role_id:
            return await message.reply('Usage: `;antispam whitelist <roleID>`')
        role = message.guild.get_role(int(role_id))
        if not role:
            return await message.reply('Invalid role!')
        if role_id in data[gid]['whitelisted']:
            return await message.reply('Role already whitelisted!')
        data[gid]['whitelisted'].append(role_id)
        save(data)
        return await message.reply(f'Whitelisted role: {role.name}')
    if sub == 'disable':
        data[gid]['enabled'] = False
        save(data)
        return await message.reply('Anti-spam disabled!')
    wl = ', '.join(f'<@&{i}>' for i in data[gid]['whitelisted']) or 'None'
    status = f'Enabled ({data[gid]["limit"]} msgs/5s)' if data[gid]['enabled'] else 'Disabled'
    embed = discord.Embed(title='Anti-Spam Settings', color=0xfdbbf5)
    embed.add_field(name='Status', value=status)
    embed.add_field(name='Whitelisted Roles', value=wl)
    await message.reply(embed=embed)
