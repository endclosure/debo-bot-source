import discord
import json
import os

FILE = './json/verify-data.json'

def load():
    return json.load(open(FILE)) if os.path.exists(FILE) else {}

def save(d):
    with open(FILE, 'w') as f:
        json.dump(d, f, indent=2)


name = 'verify'
description = 'Verify yourself in the server'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    if not message.guild:
        return await message.reply('Server only!')
    data = load()
    cfg = data.get(str(message.guild.id))
    if not cfg or not cfg.get('enabled'):
        return await message.reply('Verification is not set up in this server.')
    member = message.author
    role = message.guild.get_role(int(cfg['roleId']))
    if not role:
        return await message.reply('Verification role not found.')
    if role in member.roles:
        return await message.reply('You are already verified!')
    try:
        await member.add_roles(role)
    except Exception:
        pass
    embed = discord.Embed(
        title='Verified',
        description=f'Welcome, {member.mention}! You now have access to the server.',
        color=0x22c55e
    )
    await message.reply(embed=embed)



async def execute_verifyset(ctx, *, args: str = ''):
    message = ctx.message
    if not message.guild:
        return await message.reply('Server only!')
    if not message.author.guild_permissions.administrator:
        return await message.reply('You need Administrator permission!')

    parts = args.split()
    sub = parts[0].lower() if parts else None
    data = load()
    gid = str(message.guild.id)
    if gid not in data:
        data[gid] = {'enabled': False, 'roleId': None}

    if sub == 'disable':
        data[gid]['enabled'] = False
        save(data)
        return await message.reply('Verification disabled.')

    if sub == 'panel':
        cfg = data.get(gid)
        if not cfg or not cfg.get('enabled'):
            return await message.reply('Set up verification first with `,verifyset <role id>`')
        embed = discord.Embed(color=0xfdbbf5)
        if cfg.get('embed', {}).get('title'):
            embed.title = cfg['embed']['title']
        if cfg.get('embed', {}).get('description'):
            embed.description = cfg['embed']['description']
        if cfg.get('embed', {}).get('image'):
            embed.set_image(url=cfg['embed']['image'])
        if cfg.get('embed', {}).get('thumbnail'):
            embed.set_thumbnail(url=cfg['embed']['thumbnail'])
        view = discord.ui.View()
        view.add_item(discord.ui.Button(
            label=cfg.get('button', {}).get('label', 'Verify'),
            style=discord.ButtonStyle.success,
            custom_id='verify_click'
        ))
        return await message.channel.send(
            content=cfg.get('message') or None,
            embed=embed,
            view=view
        )

    role_id = message.role_mentions[0].id if message.role_mentions else (parts[0] if parts else None)
    if not role_id:
        return await message.reply('Provide a valid role mention or ID.')
    role = message.guild.get_role(int(role_id))
    if not role:
        return await message.reply('Provide a valid role mention or ID.')
    data[gid] = {**data[gid], 'enabled': True, 'roleId': str(role.id)}
    save(data)
    embed = discord.Embed(
        title='Verification Setup',
        description=f'Verified role set to <@&{role.id}>.\nUse `,verifyset panel` to send a verification button.\nMembers can also use `,verify` to self-verify.',
        color=0xfdbbf5
    )
    await message.reply(embed=embed)

extra_commands = [
    {'name': 'verifyset', 'aliases': ['verifysetup'], 'description': 'Setup verification. Usage: ,verifyset <role id>', 'execute': execute_verifyset}
]
