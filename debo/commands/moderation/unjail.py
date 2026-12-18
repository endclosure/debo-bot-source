import discord
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
import jail_data

name = 'unjail'
description = 'Unjail a user and restore their roles'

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
    data = jail_data.load()
    gd = jail_data.guild(data, str(message.guild.id))
    saved_roles = gd.get('jailed', {}).get(str(user.id))
    if not saved_roles:
        return await message.reply('This user is not jailed.')
    try:
        roles = [message.guild.get_role(int(rid)) for rid in saved_roles if message.guild.get_role(int(rid))]
        await member.edit(roles=roles)
        del gd['jailed'][str(user.id)]
        jail_data.save(data)
        try:
            embed = discord.Embed(title='Unjailed', description=f'You have been unjailed in **{message.guild.name}**.', color=0xfdbbf5)
            await user.send(embed=embed)
        except Exception:
            pass
        embed = discord.Embed(title='User Unjailed', description=f'**User:** {user}\n**Moderator:** {message.author}', color=0xfdbbf5)
        await message.reply(embed=embed)
    except Exception:
        await message.reply('Failed to unjail the user!')
