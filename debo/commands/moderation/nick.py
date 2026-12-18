import discord

name = 'nick'
aliases = ['nickname']
description = "Change a member's nickname"

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.guild:
        return await message.reply('Server only!')
    if not message.author.guild_permissions.manage_nicknames:
        return await message.reply('You need Manage Nicknames permission!')
    if not message.guild.me.guild_permissions.manage_nicknames:
        return await message.reply('I need Manage Nicknames permission!')
    member = message.mentions[0] if message.mentions else (message.guild.get_member(int(parts[0])) if parts and parts[0].isdigit() else None)
    if not member:
        return await message.reply('Mention a member or provide their ID.')
    if member.top_role >= message.author.top_role and message.author.id != message.guild.owner_id:
        return await message.reply('You cannot change the nickname of someone with an equal or higher role.')
    nick = ' '.join(parts[1:])
    if not nick or nick.lower() == 'reset':
        await member.edit(nick=None)
        return await message.reply(embed=discord.Embed(color=0xfdbbf5, description=f'Reset nickname for {member.mention}.'))
    if len(nick) > 32:
        return await message.reply('Nickname must be 32 characters or fewer.')
    await member.edit(nick=nick)
    await message.reply(embed=discord.Embed(color=0xfdbbf5, description=f"Set {member.mention}'s nickname to **{nick}**."))
