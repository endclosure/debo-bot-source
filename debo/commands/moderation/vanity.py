import discord
import json
import os
import asyncio

DATA_FILE = './json/vanity-data.json'

def load():
    return json.load(open(DATA_FILE)) if os.path.exists(DATA_FILE) else {}

def save(d):
    with open(DATA_FILE, 'w') as f:
        json.dump(d, f, indent=2)

name = 'vanity'
description = 'Manage vanity text system'

async def check_member(member, vanity_text, role_id, guild, notif_channel_id, custom_message, bot, image_type='bot'):
    found = False
    display = (member.nick or member.name or '').lower()
    if vanity_text.lower() in display:
        found = True
    if not found and member.activities:
        for act in member.activities:
            if act.type == discord.ActivityType.custom and hasattr(act, 'state') and act.state and vanity_text.lower() in act.state.lower():
                found = True
                break
    role = guild.get_role(int(role_id))
    if not role:
        return
    try:
        if found and role not in member.roles:
            await member.add_roles(role)
            await _send_notification(notif_channel_id, guild, member, vanity_text, custom_message, image_type, bot)
        elif not found and role in member.roles:
            await member.remove_roles(role)
    except Exception:
        pass

async def _send_notification(channel_id, guild, member, vanity_text, custom_message, image_type, bot):
    if not channel_id:
        return
    ch = guild.get_channel(int(channel_id))
    if not ch:
        return
    text = (custom_message or f'{member.mention} is now repping {vanity_text}').replace('{user}', member.mention)
    thumb = str(guild.icon.url) if image_type == 'server' and guild.icon else str(bot.user.display_avatar.url)
    embed = discord.Embed(description=text, color=0xfdbbf5)
    embed.set_thumbnail(url=thumb)
    gd = load().get(str(guild.id), {})
    if gd.get('pingUser'):
        await ch.send(member.mention)
    await ch.send(embed=embed)

def initialize_vanity_system(bot):
    @bot.event
    async def on_member_update_vanity(before, after):
        gd = load().get(str(after.guild.id))
        if not gd or not gd.get('enabled') or after.user.bot:
            return
        old_nick = (before.nick or before.name or '').lower()
        new_nick = (after.nick or after.name or '').lower()
        if old_nick != new_nick:
            await check_member(after, gd['vanityText'], gd['roleId'], after.guild, gd.get('awardChannelId'), gd.get('customMessage'), bot, gd.get('imageType', 'bot'))

    @bot.event
    async def on_presence_update_vanity(before, after):
        if not after or not after.guild or after.user.bot:
            return
        gd = load().get(str(after.guild.id))
        if not gd or not gd.get('enabled'):
            return
        old_status = next((a.state for a in (before.activities or []) if a.type == discord.ActivityType.custom), '') or ''
        new_status = next((a.state for a in (after.activities or []) if a.type == discord.ActivityType.custom), '') or ''
        if old_status.lower() != new_status.lower():
            member = after.guild.get_member(after.user.id)
            if member:
                await check_member(member, gd['vanityText'], gd['roleId'], after.guild, gd.get('awardChannelId'), gd.get('customMessage'), bot, gd.get('imageType', 'bot'))

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.author.guild_permissions.administrator:
        return await message.reply('You need Administrator permission.')
    gid = str(message.guild.id)
    data = load()
    gd = data.get(gid, {})
    sub = parts[0].lower() if parts else None

    if not sub:
        embed = discord.Embed(title='Vanity Commands', color=0xfdbbf5)
        embed.add_field(name='`,vanity set <text> <@role>`', value='Set vanity text and role', inline=False)
        embed.add_field(name='`,vanity award <channelId>`', value='Set notification channel', inline=False)
        embed.add_field(name='`,vanity message <message>`', value='Set custom message (use {user})', inline=False)
        embed.add_field(name='`,vanity image <bot|server>`', value='Set embed thumbnail', inline=False)
        embed.add_field(name='`,vanity pinguser <enable|disable>`', value='Toggle pinging the user', inline=False)
        embed.add_field(name='`,vanity view`', value='View current config', inline=False)
        return await message.reply(embed=embed)

    if sub == 'set':
        if len(parts) < 3:
            return await message.reply('Usage: `,vanity set <text> <@role>`')
        role = message.role_mentions[0] if message.role_mentions else message.guild.get_role(int(parts[-1].strip('<@&>')))
        if not role:
            return await message.reply('Role not found.')
        vanity_text = ' '.join(parts[1:-1])
        if not vanity_text:
            return await message.reply('Usage: `,vanity set <text> <@role>`')
        gd.update({'vanityText': vanity_text, 'roleId': str(role.id), 'enabled': True})
        data[gid] = gd
        save(data)
        return await message.reply(f'Vanity text set to `{vanity_text}` with role {role.name}')

    if sub == 'award':
        ch_id = parts[1] if len(parts) > 1 else None
        if not ch_id:
            return await message.reply('Usage: `,vanity award <channelId>`')
        ch = message.guild.get_channel(int(ch_id))
        if not ch:
            return await message.reply('Channel not found.')
        gd['awardChannelId'] = ch_id
        data[gid] = gd
        save(data)
        return await message.reply(f'Award channel set to {ch.name}')

    if sub == 'message':
        msg_text = ' '.join(parts[1:])
        if not msg_text:
            return await message.reply('Usage: `,vanity message <message>`')
        gd['customMessage'] = msg_text
        data[gid] = gd
        save(data)
        return await message.reply(f'Custom message set to: `{msg_text}`')

    if sub == 'image':
        img_type = parts[1].lower() if len(parts) > 1 else None
        if img_type not in ('bot', 'server'):
            return await message.reply('Usage: `,vanity image <bot|server>`')
        gd['imageType'] = img_type
        data[gid] = gd
        save(data)
        return await message.reply(f'Image type set to: {"Bot profile picture" if img_type == "bot" else "Server icon"}')

    if sub == 'pinguser':
        setting = parts[1].lower() if len(parts) > 1 else None
        if setting not in ('enable', 'disable'):
            return await message.reply('Usage: `,vanity pinguser <enable|disable>`')
        gd['pingUser'] = setting == 'enable'
        data[gid] = gd
        save(data)
        return await message.reply(f'User ping {"enabled" if setting == "enable" else "disabled"}.')

    if sub == 'view':
        if not gd.get('vanityText'):
            return await message.reply('No vanity text configured.')
        role = message.guild.get_role(int(gd['roleId'])) if gd.get('roleId') else None
        ch = message.guild.get_channel(int(gd['awardChannelId'])) if gd.get('awardChannelId') else None
        await message.reply(
            f'**Vanity Configuration:**\n'
            f'Text: `{gd["vanityText"]}`\n'
            f'Role: {role.name if role else "Not found"}\n'
            f'Award Channel: {ch.name if ch else "Not set"}\n'
            f'Custom Message: {gd.get("customMessage") or "Not set"}\n'
            f'Ping User: {"Enabled" if gd.get("pingUser") else "Disabled"}\n'
            f'Enabled: {"Yes" if gd.get("enabled") else "No"}'
        )
        return

    embed = discord.Embed(title='Vanity Commands', color=0xfdbbf5)
    await message.reply(embed=embed)
