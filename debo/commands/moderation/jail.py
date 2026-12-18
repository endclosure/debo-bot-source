import discord
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
import jail_data

name = 'jail'
description = 'Jail a user (remove all roles and restrict to jail channel)'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.guild:
        return await message.reply('This command can only be used in a server!')
    if not message.author.guild_permissions.manage_roles:
        return await message.reply('You need Manage Roles permission!')
    user = message.mentions[0] if message.mentions else None
    if not user and args:
        try:
            user = await bot.fetch_user(int(parts[0]))
        except Exception:
            user = None
    if not user:
        return await message.reply('Please mention a valid user or provide their ID!')
    member = message.guild.get_member(user.id)
    if not member:
        return await message.reply('User not found in this server!')
    if member.top_role >= message.author.top_role:
        return await message.reply('You cannot jail this user!')
    data = jail_data.load()
    gd = jail_data.guild(data, str(message.guild.id))
    if not gd.get('roleId'):
        return await message.reply('Jail role not set! Use `,jailrole <role>` to set it first.')
    role = message.guild.get_role(int(gd['roleId']))
    if not role:
        return await message.reply('Jail role not found!')
    reason = ' '.join(parts[1:]) if len(parts) > 1 else 'No reason provided'
    try:
        try:
            embed = discord.Embed(title='Jailed', description=f'**{message.guild.name}**\n{reason}', color=0xfdbbf5)
            await user.send(embed=embed)
        except Exception:
            pass
        saved_roles = [str(r.id) for r in member.roles if r.id != message.guild.id]
        await member.edit(roles=[role])
        gd['jailed'][str(user.id)] = saved_roles
        jail_data.save(data)
        embed = discord.Embed(title='User Jailed', description=f'**User:** {user}\n**Reason:** {reason}\n**Moderator:** {message.author}', color=0xfdbbf5)
        await message.reply(embed=embed)
    except Exception:
        await message.reply('Failed to jail the user!')
