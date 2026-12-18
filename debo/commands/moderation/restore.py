import discord
import json
import os

name = 'restore'
description = 'Restores a server backup.'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.guild:
        return await message.reply('This command can only be used in a server!')
    if not message.author.guild_permissions.administrator:
        return await message.reply('You need Administrator permission to restore the server!')
    backup_path = f'./backups/{message.guild.id}.json'
    if not os.path.exists(backup_path):
        return await message.reply('No backup found for this server! Use `,backup` to create one first.')
    msg = await message.reply('Starting server restore, this may take a while.')
    try:
        with open(backup_path) as f:
            backup_data = json.load(f)
        guild = message.guild
        if backup_data.get('icon'):
            try:
                import aiohttp
                async with aiohttp.ClientSession() as s:
                    async with s.get(backup_data['icon']) as r:
                        await guild.edit(icon=await r.read())
            except Exception:
                pass
        role_map = {str(guild.id): str(guild.id)}
        for role_data in sorted(backup_data.get('roles', []), key=lambda r: r['position']):
            try:
                existing = guild.get_role(int(role_data['id'])) or discord.utils.get(guild.roles, name=role_data['name'])
                color = discord.Color(int(role_data['color'].lstrip('#'), 16)) if role_data.get('color') and role_data['color'] != '#000000' else discord.Color.default()
                perms = discord.Permissions(int(role_data['permissions']))
                if existing:
                    await existing.edit(name=role_data['name'], color=color, hoist=role_data['hoist'], permissions=perms, mentionable=role_data['mentionable'])
                    role_map[role_data['id']] = str(existing.id)
                else:
                    new_role = await guild.create_role(name=role_data['name'], color=color, hoist=role_data['hoist'], permissions=perms, mentionable=role_data['mentionable'])
                    role_map[role_data['id']] = str(new_role.id)
            except Exception:
                pass
        cat_map = {}
        for cat in [c for c in backup_data.get('channels', []) if c['type'] == 4]:
            try:
                overwrites = _build_overwrites(guild, cat.get('permissionOverwrites', []), role_map)
                existing = guild.get_channel(int(cat['id'])) or discord.utils.get(guild.categories, name=cat['name'])
                if existing:
                    await existing.edit(name=cat['name'], overwrites=overwrites)
                    cat_map[cat['id']] = str(existing.id)
                else:
                    new_cat = await guild.create_category(name=cat['name'], overwrites=overwrites)
                    cat_map[cat['id']] = str(new_cat.id)
            except Exception:
                pass
        for ch in [c for c in backup_data.get('channels', []) if c['type'] != 4]:
            try:
                overwrites = _build_overwrites(guild, ch.get('permissionOverwrites', []), role_map)
                parent_id = cat_map.get(ch.get('parentId'))
                parent = guild.get_channel(int(parent_id)) if parent_id else None
                existing = guild.get_channel(int(ch['id']))
                opts = dict(name=ch['name'], overwrites=overwrites, category=parent, topic=ch.get('topic'), nsfw=ch.get('nsfw', False))
                if existing:
                    await existing.edit(**{k: v for k, v in opts.items() if v is not None})
                else:
                    ch_type = discord.ChannelType(ch['type'])
                    if ch_type == discord.ChannelType.text:
                        await guild.create_text_channel(**opts)
                    elif ch_type == discord.ChannelType.voice:
                        await guild.create_voice_channel(name=ch['name'], overwrites=overwrites, category=parent)
            except Exception:
                pass
        embed = discord.Embed(title='Restore Complete', description=f'Server has been successfully restored by {message.author}.', color=0x00ff00)
        first_ch = next((c for c in guild.channels if isinstance(c, discord.TextChannel)), None)
        if first_ch:
            await first_ch.send(embed=embed)
    except Exception as e:
        await msg.edit(content=f'An error occurred during server restoration: {e}')

def _build_overwrites(guild, raw, role_map):
    overwrites = {}
    for o in raw:
        mapped_id = role_map.get(o['id'], o['id'])
        target = guild.get_role(int(mapped_id)) or guild.get_member(int(mapped_id))
        if not target:
            continue
        allow = discord.Permissions(int(o['allow']))
        deny = discord.Permissions(int(o['deny']))
        overwrites[target] = discord.PermissionOverwrite.from_pair(allow, deny)
    return overwrites
