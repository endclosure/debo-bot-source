import discord
import json
import os
import re

FILE = './json/wordfilter-data.json'

def load():
    return json.load(open(FILE)) if os.path.exists(FILE) else {}

def save(d):
    with open(FILE, 'w') as f:
        json.dump(d, f, indent=2)

name = 'filter'
aliases = ['wordfilter', 'wf']
description = 'Manage word filter'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.guild:
        return await message.reply('Server only!')
    if not message.author.guild_permissions.manage_messages:
        return await message.reply('You need Manage Messages permission!')
    data = load()
    gid = str(message.guild.id)
    if gid not in data:
        data[gid] = {'enabled': True, 'words': [], 'patterns': [], 'exemptRoles': [], 'exemptChannels': [], 'mode': 'contains'}
    sub = parts[0].lower() if parts else None

    if not sub or sub == 'list':
        words = data[gid]['words']
        embed = discord.Embed(title='Word Filter List', color=0xfdbbf5)
        embed.description = '\n'.join(f'`{i+1}.` {w}' for i, w in enumerate(words)) if words else '*No words filtered*'
        embed.set_footer(text=f'Filter is {"enabled" if data[gid]["enabled"] else "disabled"} • {len(words)} word(s)')
        return await message.reply(embed=embed)

    if sub == 'add':
        word = ' '.join(parts[1:]).lower().strip()
        if not word:
            return await message.reply('Provide a word to filter.')
        if word in data[gid]['words']:
            return await message.reply(f'**{word}** is already filtered.')
        data[gid]['words'].append(word)
        save(data)
        return await message.reply(embed=discord.Embed(color=0x22c55e, description=f'✅ Added **{word}** to the word filter.'))

    if sub in ('remove', 'delete'):
        word = ' '.join(parts[1:]).lower().strip()
        if word not in data[gid]['words']:
            return await message.reply(f'**{word}** is not in the filter list.')
        data[gid]['words'].remove(word)
        save(data)
        return await message.reply(embed=discord.Embed(color=0xef4444, description=f'🗑️ Removed **{word}** from the word filter.'))

    if sub == 'import':
        raw = ' '.join(parts[1:])
        if not raw:
            return await message.reply('Provide words separated by commas or spaces.')
        incoming = [w.lower().strip() for w in re.split(r'[,\s]+', raw) if w.strip()]
        added = [w for w in incoming if w not in data[gid]['words']]
        data[gid]['words'].extend(added)
        save(data)
        skipped = len(incoming) - len(added)
        desc = f'✅ Added **{len(added)}** word(s){f" ({skipped} already existed)" if skipped else ""}' if added else f'All {skipped} word(s) were already in the filter.'
        return await message.reply(embed=discord.Embed(color=0x22c55e, description=desc))

    if sub == 'clear':
        data[gid]['words'] = []
        save(data)
        return await message.reply('Cleared all filtered words.')

    if sub == 'enable':
        data[gid]['enabled'] = True
        save(data)
        return await message.reply('Word filter enabled.')

    if sub == 'disable':
        data[gid]['enabled'] = False
        save(data)
        return await message.reply('Word filter disabled.')

    if sub == 'whitelist':
        role = message.role_mentions[0] if message.role_mentions else (message.guild.get_role(int(parts[1])) if len(parts) > 1 and parts[1].isdigit() else None)
        if not role:
            return await message.reply('Mention a role or provide a role ID.')
        if 'whitelistedRoles' not in data[gid]:
            data[gid]['whitelistedRoles'] = []
        if str(role.id) in data[gid]['whitelistedRoles']:
            return await message.reply(f'{role.mention} is already whitelisted.')
        data[gid]['whitelistedRoles'].append(str(role.id))
        save(data)
        return await message.reply(embed=discord.Embed(color=0x22c55e, description=f'✅ {role.mention} is now whitelisted from the word filter.'))

    if sub == 'unwhitelist':
        role = message.role_mentions[0] if message.role_mentions else (message.guild.get_role(int(parts[1])) if len(parts) > 1 and parts[1].isdigit() else None)
        if not role:
            return await message.reply('Mention a role or provide a role ID.')
        wl = data[gid].get('whitelistedRoles', [])
        if str(role.id) not in wl:
            return await message.reply(f'{role.mention} is not whitelisted.')
        wl.remove(str(role.id))
        save(data)
        return await message.reply(embed=discord.Embed(color=0xef4444, description=f'🗑️ {role.mention} removed from filter whitelist.'))

    await message.reply('Usage: `;filter add <word>` | `;filter remove <word>` | `;filter list` | `;filter clear` | `;filter enable/disable`')
