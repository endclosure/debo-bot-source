import discord
import re
from datetime import timedelta

DURATION_MAP = {'s': 1, 'm': 60, 'h': 3600, 'd': 86400}

def parse_duration(s):
    m = re.match(r'^(\d+)(s|m|h|d)$', s)
    if not m:
        return None
    return int(m.group(1)) * DURATION_MAP[m.group(2)]

name = 'timeout'
aliases = ['untimeout']
description = 'Timeout or untimeout a user'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.guild:
        return await message.reply('This command can only be used in a server!')
    if not message.author.guild_permissions.moderate_members:
        return await message.reply('You need Moderate Members permission!')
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
        return await message.reply('That user is not in this server!')
    if member.top_role >= message.author.top_role:
        return await message.reply('You cannot timeout this user!')
    is_undo = ctx.invoked_with.lower() == 'untimeout'
    if is_undo:
        reason = ' '.join(parts[1:]) if len(parts) > 1 else 'No reason provided'
        try:
            await member.timeout(None, reason=reason)
            embed = discord.Embed(title='Timeout Removed', description=f'**User:** {user}\n**Reason:** {reason}\n**Moderator:** {message.author}', color=0xfdbbf5)
            await message.reply(embed=embed)
        except Exception:
            await message.reply('Failed to remove timeout!')
        return
    duration_str = parts[1] if len(parts) > 1 else None
    if not duration_str:
        return await message.reply('Please provide a duration! (e.g. 10m, 1h, 1d)')
    seconds = parse_duration(duration_str)
    if not seconds:
        return await message.reply('Invalid duration! Use format: 10s, 5m, 2h, 1d')
    reason = ' '.join(parts[2:]) if len(parts) > 2 else 'No reason provided'
    try:
        await member.timeout(timedelta(seconds=seconds), reason=reason)
        embed = discord.Embed(title='User Timed Out', description=f'**User:** {user}\n**Duration:** {duration_str}\n**Reason:** {reason}\n**Moderator:** {message.author}', color=0xfdbbf5)
        await message.reply(embed=embed)
    except Exception:
        await message.reply('Failed to timeout the user!')
