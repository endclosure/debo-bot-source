import discord

name = 'unlock'
description = 'Unlock a channel to restore messaging permissions'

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
            await channel.set_permissions(role, send_messages=None, send_messages_in_threads=None, create_public_threads=None, create_private_threads=None)
        embed = discord.Embed(title='Channel Unlocked', description=f'**Channel:** {channel.mention}\n**Reason:** {reason}\n**Moderator:** {message.author}', color=0xfdbbf5)
        await message.reply(embed=embed)
    except Exception:
        await message.reply('Failed to unlock the channel!')
