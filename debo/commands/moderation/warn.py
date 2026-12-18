import discord
import json
import os
from datetime import timedelta

DATA_FILE = './json/warnings-data.json'

name = 'warn'
aliases = []
description = 'Warn a user'


def load():
    return json.load(open(DATA_FILE)) if os.path.exists(DATA_FILE) else {}


def save(d):
    with open(DATA_FILE, 'w') as f:
        json.dump(d, f, indent=2)


async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.guild:
        return await message.reply('This command can only be used in a server!')
    if not message.author.guild_permissions.moderate_members:
        return await message.reply('You need Moderate Members permission!')

    action = parts[0].lower() if parts else None

    if action in ('list', 'warnings'):
        user = message.mentions[0] if message.mentions else None
        if not user and len(parts) > 1:
            try:
                user = await bot.fetch_user(int(parts[1]))
            except Exception:
                user = None
        if not user:
            return await message.reply('Please mention a valid user!')
        data = load()
        warns = data.get(str(user.id), [])
        if not warns:
            return await message.reply(f'{user} has no warnings.')
        embed = discord.Embed(title=f'Warnings for {user}', color=0xfdbbf5)
        for i, w in enumerate(warns):
            embed.add_field(name=f'Warning #{i + 1}', value=f'**Reason:** {w["reason"]}\n**Moderator:** {w["moderator"]}\n**Date:** {w["date"]}', inline=False)
        return await message.reply(embed=embed)

    if action in ('remove', 'unwarn'):
        user = message.mentions[0] if message.mentions else None
        if not user and len(parts) > 1:
            try:
                user = await bot.fetch_user(int(parts[1]))
            except Exception:
                user = None
        if not user:
            return await message.reply('Please mention a valid user!')
        try:
            warn_id = int(parts[2]) - 1
        except (IndexError, ValueError):
            return await message.reply('Please provide a warning number!')
        data = load()
        warns = data.get(str(user.id), [])
        if warn_id < 0 or warn_id >= len(warns):
            return await message.reply('Invalid warning ID!')
        removed = warns.pop(warn_id)
        data[str(user.id)] = warns
        save(data)
        try:
            await user.send(embed=discord.Embed(title='Warning Removed', description=f'**{message.guild.name}**\nWarning removed by moderator', color=0xfdbbf5))
        except Exception:
            pass
        return await message.reply(embed=discord.Embed(title='Warning Removed', description=f'Removed warning from {user}\n**Reason:** {removed["reason"]}', color=0xfdbbf5))

    user = message.mentions[0] if message.mentions else None
    if not user and args:
        try:
            user = await bot.fetch_user(int(parts[0]))
        except Exception:
            user = None
    if not user:
        return await message.reply('Please mention a valid user!')
    member = message.guild.get_member(user.id)
    if not member:
        return await message.reply('User not found in this server!')

    reason = ' '.join(parts[1:]) if len(parts) > 1 else 'No reason provided'
    data = load()
    warns = data.get(str(user.id), [])
    warns.append({'reason': reason, 'moderator': str(message.author), 'date': discord.utils.utcnow().strftime('%Y-%m-%d %H:%M UTC')})
    data[str(user.id)] = warns
    save(data)

    try:
        await user.send(embed=discord.Embed(title='Warned', description=f'**{message.guild.name}**\n{reason}', color=0xfdbbf5))
    except Exception:
        pass

    await message.reply(embed=discord.Embed(
        title='User Warned',
        description=f'**User:** {user}\n**Reason:** {reason}\n**Moderator:** {message.author}\n**Total Warnings:** {len(warns)}',
        color=0xfdbbf5
    ))

    if len(warns) >= 3:
        try:
            await member.timeout(timedelta(minutes=10), reason='Auto-timeout: 3+ warnings')
            await message.channel.send(f'{user} has been automatically timed out for 10 minutes (3+ warnings).')
        except Exception:
            pass
