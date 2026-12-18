import discord
import json
import os

name = 'backup'
description = 'Creates a backup of the server layout and assets.'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.guild:
        return await message.reply('This command can only be used in a server!')
    if not message.author.guild_permissions.administrator:
        return await message.reply('You need Administrator permission to backup the server!')
    msg = await message.reply('Starting server backup... This might take a moment.')
    try:
        guild = message.guild
        backup_data = {
            'guildId': str(guild.id),
            'name': guild.name,
            'icon': str(guild.icon.url) if guild.icon else None,
            'timestamp': int(__import__('time').time() * 1000),
            'roles': [],
            'channels': [],
            'emojis': [],
            'stickers': []
        }
        for role in sorted(guild.roles, key=lambda r: r.position, reverse=True):
            if role.managed or role.id == guild.id:
                continue
            backup_data['roles'].append({
                'id': str(role.id), 'name': role.name, 'color': str(role.color),
                'hoist': role.hoist, 'permissions': str(role.permissions.value),
                'position': role.position, 'mentionable': role.mentionable
            })
        for channel in sorted(guild.channels, key=lambda c: c.position):
            overwrites = []
            for target, overwrite in channel.overwrites.items():
                allow, deny = overwrite.pair()
                overwrites.append({'id': str(target.id), 'type': 0 if isinstance(target, discord.Role) else 1, 'allow': str(allow.value), 'deny': str(deny.value)})
            backup_data['channels'].append({
                'id': str(channel.id), 'name': channel.name, 'type': channel.type.value,
                'parentId': str(channel.category_id) if channel.category_id else None,
                'position': channel.position,
                'topic': getattr(channel, 'topic', None),
                'nsfw': getattr(channel, 'nsfw', False),
                'rateLimitPerUser': getattr(channel, 'slowmode_delay', 0),
                'bitrate': getattr(channel, 'bitrate', None),
                'userLimit': getattr(channel, 'user_limit', None),
                'permissionOverwrites': overwrites
            })
        for emoji in guild.emojis:
            backup_data['emojis'].append({'name': emoji.name, 'url': str(emoji.url)})
        for sticker in guild.stickers:
            backup_data['stickers'].append({'name': sticker.name, 'url': str(sticker.url)})
        os.makedirs('./backups', exist_ok=True)
        with open(f'./backups/{guild.id}.json', 'w') as f:
            json.dump(backup_data, f, indent=4)
        embed = discord.Embed(title='Backup Complete', description='Server has been successfully backed up.\nTo restore, use `,restore`.', color=0x00ff00)
        await msg.edit(content=None, embed=embed)
    except Exception as e:
        await msg.edit(content=f'An error occurred while creating the backup: {e}')
