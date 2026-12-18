import discord
import json, os

DATA_FILE = './json/antilink-data.json'

def load():
    return json.load(open(DATA_FILE)) if os.path.exists(DATA_FILE) else {}

def save(d):
    with open(DATA_FILE, 'w') as f:
        json.dump(d, f, indent=2)

name = 'antilink'
description = 'Configure anti-link system'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    parts = args.split()
    if not message.author.guild_permissions.administrator:
        return await message.reply('You need Administrator permission!')
    data = load()
    gid = str(message.guild.id)
    if gid not in data:
        data[gid] = {'enabled': False, 'whitelisted': []}
    sub = parts[0].lower() if parts else None
    if sub == 'enable':
        data[gid]['enabled'] = True
        save(data)
        embed = discord.Embed(title='Anti-Link Enabled', description='Links will be automatically deleted from non-whitelisted users.', color=0xfdbbf5)
        return await message.reply(embed=embed)
    if sub == 'disable':
        data[gid]['enabled'] = False
        save(data)
        return await message.reply('Anti-link disabled!')
    if sub == 'whitelist':
        role_id = parts[1].strip('<@&>') if len(parts) > 1 else None
        if not role_id:
            return await message.reply('Usage: `;antilink whitelist <roleID>`')
        role = message.guild.get_role(int(role_id))
        if not role:
            return await message.reply('Invalid role!')
        stored = str(role.id)
        if stored in {str(x) for x in data[gid]['whitelisted']}:
            return await message.reply('Role already whitelisted!')
        data[gid]['whitelisted'].append(stored)
        save(data)
        return await message.reply(f'Whitelisted role: {role.name}')
    wl = ', '.join(f'<@&{i}>' for i in data[gid]['whitelisted']) or 'None'
    embed = discord.Embed(title='Anti-Link Settings', color=0xfdbbf5)
    embed.add_field(name='Status', value='Enabled' if data[gid]['enabled'] else 'Disabled')
    embed.add_field(name='Whitelisted Roles', value=wl)
    await message.reply(embed=embed)
