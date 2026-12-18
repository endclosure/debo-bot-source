import discord

name = 'ban'
description = 'Ban a user from the server'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.guild:
        return await message.reply('This command can only be used in a server!')
    if not message.author.guild_permissions.ban_members:
        return await message.reply('You need Ban Members permission!')
    user = message.mentions[0] if message.mentions else None
    if not user and args:
        try:
            user = await bot.fetch_user(int(parts[0]))
        except Exception:
            user = None
    if not user:
        return await message.reply('Please mention a valid user or provide their ID!')
    member = message.guild.get_member(user.id)
    if member and member.top_role >= message.author.top_role:
        return await message.reply('You cannot ban this user!')
    reason = ' '.join(parts[1:]) if parts and len(parts) > 1 else 'No reason provided'
    try:
        try:
            embed = discord.Embed(title='Banned', description=f'**{message.guild.name}**\n{reason}', color=0xfdbbf5)
            await user.send(embed=embed)
        except Exception:
            pass
        await message.guild.ban(user, reason=reason)
        embed = discord.Embed(title='User Banned', description=f'**User:** {user}\n**Reason:** {reason}\n**Moderator:** {message.author}', color=0xfdbbf5)
        await message.reply(embed=embed)
    except Exception:
        await message.reply('Failed to ban the user!')
