import discord
import json
import os
import asyncio
import time

DATA_FILE = './json/antiraid-data.json'

def load():
    return json.load(open(DATA_FILE)) if os.path.exists(DATA_FILE) else {}

def save(d):
    with open(DATA_FILE, 'w') as f:
        json.dump(d, f, indent=2)

_join_tracker = {}
_lockdowns = set()

async def check_member_join(member):
    gid = str(member.guild.id)
    data = load()
    cfg = data.get(gid)
    if not cfg or not cfg.get('enabled'):
        return
    now = time.time()
    joins = [t for t in _join_tracker.get(gid, []) if now - t < 60]
    joins.append(now)
    _join_tracker[gid] = joins
    account_age_days = (now - member.created_at.timestamp()) / 86400
    too_new = account_age_days < cfg.get('minAge', 7)
    is_raid = len(joins) >= cfg.get('threshold', 10) or too_new
    if not is_raid:
        return
    alert_ch_id = cfg.get('alertChannel')
    if alert_ch_id:
        ch = member.guild.get_channel(int(alert_ch_id))
        if ch:
            embed = discord.Embed(title='Raid Detected', description=f'{len(joins)} joins in 60s. Action: **{cfg.get("action")}**\nTriggered by: {member}', color=0xef4444)
            await ch.send(embed=embed)
    action = cfg.get('action', 'ban')
    if action == 'ban':
        await member.ban(reason='Antiraid: raid detected')
    elif action == 'kick':
        await member.kick(reason='Antiraid: raid detected')
    elif action == 'lockdown' and gid not in _lockdowns:
        _lockdowns.add(gid)
        channels = [c for c in member.guild.channels if isinstance(c, discord.TextChannel)]
        for ch in channels:
            await ch.set_permissions(member.guild.default_role, send_messages=False)
        await asyncio.sleep(300)
        for ch in channels:
            await ch.set_permissions(member.guild.default_role, send_messages=None)
        _lockdowns.discard(gid)
        if alert_ch_id:
            alert_ch = member.guild.get_channel(int(alert_ch_id))
            if alert_ch:
                await alert_ch.send('Lockdown lifted automatically after 5 minutes.')

name = 'antiraid'
description = 'Configure anti-raid system'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    parts = args.split()
    if not message.author.guild_permissions.administrator:
        return await message.reply('You need Administrator permission!')
    data = load()
    gid = str(message.guild.id)
    if gid not in data:
        data[gid] = {'enabled': False, 'threshold': 10, 'minAge': 7, 'action': 'ban', 'alertChannel': None}
    cfg = data[gid]
    sub = parts[0].lower() if parts else None
    if sub == 'enable':
        cfg['enabled'] = True
        save(data)
        return await message.reply(embed=discord.Embed(description='Anti-raid **enabled**.', color=0xfdbbf5))
    if sub == 'disable':
        cfg['enabled'] = False
        save(data)
        return await message.reply('Anti-raid disabled.')
    if sub == 'threshold':
        val = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else None
        if not val:
            return await message.reply('Usage: `;antiraid threshold <number>`')
        cfg['threshold'] = val
        save(data)
        return await message.reply(f'Threshold set to **{val}** joins/60s.')
    if sub == 'minage':
        val = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else None
        if val is None:
            return await message.reply('Usage: `;antiraid minage <days>`')
        cfg['minAge'] = val
        save(data)
        return await message.reply(f'Minimum account age set to **{val}** days.')
    if sub == 'action':
        action = parts[1].lower() if len(parts) > 1 else None
        if action not in ('ban', 'kick', 'lockdown'):
            return await message.reply('Usage: `;antiraid action <ban|kick|lockdown>`')
        cfg['action'] = action
        save(data)
        return await message.reply(f'Action set to **{action}**.')
    if sub == 'alertchannel':
        ch = message.channel_mentions[0] if message.channel_mentions else None
        if not ch:
            return await message.reply('Mention a channel.')
        cfg['alertChannel'] = str(ch.id)
        save(data)
        return await message.reply(f'Alert channel set to {ch.mention}.')
    embed = discord.Embed(title='Anti-Raid Settings', color=0xfdbbf5)
    embed.add_field(name='Status', value='Enabled' if cfg['enabled'] else 'Disabled', inline=True)
    embed.add_field(name='Threshold', value=f'{cfg["threshold"]} joins/60s', inline=True)
    embed.add_field(name='Min Age', value=f'{cfg["minAge"]} days', inline=True)
    embed.add_field(name='Action', value=cfg['action'], inline=True)
    await message.reply(embed=embed)
