import discord
import json
import os
import asyncio

DATA_FILE = './json/autoresponder-data.json'

def load():
    return json.load(open(DATA_FILE)) if os.path.exists(DATA_FILE) else {}

def save(d):
    with open(DATA_FILE, 'w') as f:
        json.dump(d, f, indent=2)

def get_guild(data, gid):
    if gid not in data:
        data[gid] = {'triggers': {}, 'allowedRoles': []}
    return data[gid]

def apply_variables(text, message):
    return (text
        .replace('{user}', message.author.mention)
        .replace('{username}', message.author.name)
        .replace('{server}', message.guild.name)
        .replace('{membercount}', str(message.guild.member_count))
        .replace('{channel}', message.channel.mention))

name = 'autoresponder'
aliases = ['ar']
description = 'Manage autoresponder triggers'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.author.guild_permissions.manage_messages:
        return await message.reply('You need Manage Messages permission!')
    data = load()
    gid = str(message.guild.id)
    guild = get_guild(data, gid)
    sub = parts[0].lower() if parts else None

    if sub == 'add':
        full = ' '.join(parts[1:])
        if '|' in full:
            trigger, response = full.split('|', 1)
            trigger, response = trigger.strip().lower(), response.strip()
        else:
            parts = full.split()
            if len(parts) < 2:
                return await message.reply('Usage: `;ar add <trigger> <response>`')
            trigger, response = parts[0].lower(), ' '.join(parts[1:])
        if not trigger or not response:
            return await message.reply('Trigger and response cannot be empty.')
        if trigger in guild['triggers']:
            return await message.reply(f'Trigger `{trigger}` already exists. Use `ar update` to change it.')
        guild['triggers'][trigger] = {'response': response}
        save(data)
        embed = discord.Embed(title='Autoresponder Added', color=0xfdbbf5)
        embed.add_field(name='Trigger', value=f'`{trigger}`')
        embed.add_field(name='Response', value=response)
        return await message.reply(embed=embed)

    if sub == 'remove':
        trigger = ' '.join(parts[1:]).lower()
        if not trigger or trigger not in guild['triggers']:
            return await message.reply(f'No trigger found for `{trigger}`.')
        del guild['triggers'][trigger]
        save(data)
        return await message.reply(f'Removed trigger `{trigger}`.')

    if sub == 'update':
        full = ' '.join(parts[1:])
        if '|' in full:
            trigger, response = full.split('|', 1)
            trigger, response = trigger.strip().lower(), response.strip()
        else:
            parts = full.split()
            if len(parts) < 2:
                return await message.reply('Usage: `;ar update <trigger> <new response>`')
            trigger, response = parts[0].lower(), ' '.join(parts[1:])
        if trigger not in guild['triggers']:
            return await message.reply(f'No trigger found for `{trigger}`.')
        existing = guild['triggers'][trigger] if isinstance(guild['triggers'][trigger], dict) else {}
        guild['triggers'][trigger] = {**existing, 'response': response}
        save(data)
        embed = discord.Embed(title='Autoresponder Updated', color=0xfdbbf5)
        embed.add_field(name='Trigger', value=f'`{trigger}`')
        embed.add_field(name='New Response', value=response)
        return await message.reply(embed=embed)

    if sub == 'list':
        entries = list(guild['triggers'].items())
        if not entries:
            return await message.reply('No autoresponders set up.')
        lines = []
        for i, (t, entry) in enumerate(entries):
            r = entry['response'] if isinstance(entry, dict) else entry
            lines.append(f'**{i+1}.** `{t}` → {r[:50]}{"…" if len(r) > 50 else ""}')
        embed = discord.Embed(title=f'Autoresponders ({len(entries)})', description='\n'.join(lines), color=0xfdbbf5)
        return await message.reply(embed=embed)

    if sub == 'variables':
        embed = discord.Embed(title='Autoresponder Variables', description='`{user}`: Mentions the user\n`{username}`: User\'s name\n`{server}`: Server name\n`{membercount}`: Member count\n`{channel}`: Mentions the channel', color=0xfdbbf5)
        return await message.reply(embed=embed)

    embed = discord.Embed(title='Autoresponder', description='`;ar add <trigger> | <response>`\n`;ar remove <trigger>`\n`;ar update <trigger> | <response>`\n`;ar list`\n`;ar variables`', color=0xfdbbf5)
    await message.reply(embed=embed)

async def handle_message(message):
    if message.author.bot or not message.guild:
        return
    data = load()
    guild = data.get(str(message.guild.id))
    if not guild or not guild.get('triggers'):
        return
    content = message.content.lower()
    for trigger, entry in guild['triggers'].items():
        if trigger in content:
            response = entry['response'] if isinstance(entry, dict) else entry
            self_destruct = entry.get('self_destruct') if isinstance(entry, dict) else None
            delete_trigger = entry.get('delete_trigger', False) if isinstance(entry, dict) else False
            if delete_trigger:
                await message.delete()
            sent = await message.channel.send(apply_variables(response, message))
            if sent and self_destruct:
                await asyncio.sleep(self_destruct)
                await sent.delete()
            break
