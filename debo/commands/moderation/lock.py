import discord

name = 'lock'
description = 'Lock a channel so users cannot send messages'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.guild:
        return await message.reply('This command can only be used in a server!')
    if not message.author.guild_permissions.manage_channels:
        return await message.reply('You need Manage Channels permission!')
    channel = message.channel_mentions[0] if message.channel_mentions else message.channel
    reason = ' '.join(parts) or 'No reason provided'
    try:
        for role in message.guild.roles:
            if role.permissions.administrator or role.permissions.manage_channels:
                continue
            if message.guild.me.top_role <= role:
                continue
            await channel.set_permissions(role, send_messages=False, send_messages_in_threads=False, create_public_threads=False, create_private_threads=False)
        embed = discord.Embed(title='Channel Locked', description=f'**Channel:** {channel.mention}\n**Reason:** {reason}\n**Moderator:** {message.author}', color=0xfdbbf5)
        await message.reply(embed=embed)
    except Exception:
        await message.reply('Failed to lock the channel!')
