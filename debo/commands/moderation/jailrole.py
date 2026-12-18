import discord
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
import jail_data

name = 'jailrole'
description = 'Set the jail role for the server'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.author.guild_permissions.administrator:
        return await message.reply('You need Administrator permission!')
    role = message.role_mentions[0] if message.role_mentions else None
    if not role and args:
        role = message.guild.get_role(int(parts[0])) if parts[0].isdigit() else discord.utils.find(lambda r: r.name.lower() == ' '.join(parts).lower(), message.guild.roles)
    if not role:
        return await message.reply('Please mention a valid role, provide its ID, or type its name!')
    data = jail_data.load()
    gd = jail_data.guild(data, str(message.guild.id))
    gd['roleId'] = str(role.id)
    jail_data.save(data)
    embed = discord.Embed(title='Jail Role Set', description=f'Jail role has been set to: {role.mention}', color=0xfdbbf5)
    await message.reply(embed=embed)
