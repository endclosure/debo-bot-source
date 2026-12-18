import discord

name = 'unban'
description = 'Unban a user from the server'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.guild:
        return await message.reply('This command can only be used in a server!')
    if not message.author.guild_permissions.ban_members:
        return await message.reply('You need Ban Members permission!')
    user_id = parts[0] if parts else None
    if not user_id:
        return await message.reply('Please provide a user ID!')
    reason = ' '.join(parts[1:]) if len(parts) > 1 else 'No reason provided'
    try:
        user = await bot.fetch_user(int(user_id))
        if not user:
            return await message.reply('Could not find that user!')
        await message.guild.unban(user, reason=reason)
        embed = discord.Embed(title='User Unbanned', description=f'**User:** {user}\n**Reason:** {reason}\n**Moderator:** {message.author}', color=0xfdbbf5)
        await message.reply(embed=embed)
    except Exception:
        await message.reply('Failed to unban the user!')
