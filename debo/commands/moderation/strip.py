import discord
import json
import os

name = 'strip'
description = 'Strip all roles from a member except the autorole'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.author.guild_permissions.manage_roles:
        return await message.reply('You need Manage Roles permission.')
    target = message.mentions[0] if message.mentions else None
    if not target and args:
        try:
            target = await message.guild.fetch_member(int(parts[0]))
        except Exception:
            pass
    if not target:
        return await message.reply('Usage: `,strip <@user>`')
    if target.top_role >= message.author.top_role:
        return await message.reply('You cannot strip roles from someone with an equal or higher role.')
    autorole_data = json.load(open('./json/autorole-data.json')) if os.path.exists('./json/autorole-data.json') else {}
    autorole_id = autorole_data.get(str(message.guild.id), {}).get('roleId')
    to_remove = [r for r in target.roles if r.id != message.guild.id and str(r.id) != autorole_id and r < message.guild.me.top_role]
    if not to_remove:
        return await message.reply('No roles to strip.')
    try:
        keep = [r for r in target.roles if r.id == message.guild.id or str(r.id) == autorole_id]
        await target.edit(roles=keep)
    except Exception as e:
        return await message.reply(f'Failed to strip roles: {e}')
    embed = discord.Embed(title='Roles Stripped', description=f'Stripped **{len(to_remove)}** role(s) from {target.mention}{f" (kept <@&{autorole_id}>)" if autorole_id else ""}.', color=0xfdbbf5)
    await message.reply(embed=embed)
