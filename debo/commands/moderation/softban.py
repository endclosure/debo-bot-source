import discord

name = 'softban'
description = 'Softban a user (ban + immediate unban to delete messages)'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.guild:
        return await message.reply('Server only!')
    if not message.author.guild_permissions.ban_members:
        return await message.reply('You need Ban Members permission!')
    if not message.guild.me.guild_permissions.ban_members:
        return await message.reply('I need Ban Members permission!')
    user = message.mentions[0] if message.mentions else None
    if not user and args:
        try:
            user = await bot.fetch_user(int(parts[0]))
        except Exception:
            user = None
    if not user:
        return await message.reply('Mention a user or provide their ID.')
    member = message.guild.get_member(user.id)
    if member and member.top_role >= message.author.top_role:
        return await message.reply('You cannot softban this user!')
    reason = ' '.join(parts[1:]) if len(parts) > 1 else 'No reason provided'
    try:
        try:
            embed = discord.Embed(title='Softbanned', description=f'**{message.guild.name}**\n{reason}', color=0xfdbbf5)
            await user.send(embed=embed)
        except Exception:
            pass
        await message.guild.ban(user, reason=reason, delete_message_days=7)
        await message.guild.unban(user, reason='Softban: immediate unban')
        embed = discord.Embed(title='User Softbanned', description=f'**User:** {user}\n**Reason:** {reason}\n**Moderator:** {message.author}\n*7 days of messages deleted*', color=0xfdbbf5)
        await message.reply(embed=embed)
    except Exception:
        await message.reply('Failed to softban the user.')
