import discord
import json
import os
import time

FILE = './json/dropped-vanitys.json'
DATA_FILE = './json/embed-color-data.json'

def load():
    return json.load(open(FILE, encoding='utf-8')) if os.path.exists(FILE) else []

def save(data):
    with open(FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def get_embed_color(guild_id):
    if os.path.exists(DATA_FILE):
        data = json.load(open(DATA_FILE))
        hex_color = data.get('guilds', {}).get(str(guild_id), '#fdbbf5')
    else:
        hex_color = '#fdbbf5'
    return int(hex_color.lstrip('#'), 16)

def track_dropped_vanity(before, after):
    if not before.vanity_url_code or after.vanity_url_code == before.vanity_url_code:
        return
    lst = load()
    lst.insert(0, {
        'code': before.vanity_url_code,
        'guildName': before.name,
        'droppedAt': int(time.time() * 1000)
    })
    if len(lst) > 50:
        lst.pop()
    save(lst)

name = 'vanitys'
description = 'Shows recently dropped Discord vanity URLs'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    lst = load()
    color = get_embed_color(message.guild.id if message.guild else None)

    if not lst:
        return await message.reply('No dropped vanitys tracked yet.')

    now_ms = int(time.time() * 1000)
    lines = []
    for i, entry in enumerate(lst[:20]):
        ago_s = (now_ms - entry['droppedAt']) // 1000
        if ago_s < 60:
            t = f'{ago_s}s ago'
        elif ago_s < 3600:
            t = f'{ago_s // 60}m ago'
        else:
            t = f'{ago_s // 3600}h ago'
        lines.append(f'**{i+1}.** `discord.gg/{entry["code"]}`: dropped by **{entry["guildName"]}** ({t})')

    embed = discord.Embed(
        title='Recently Dropped Vanity URLs',
        description='\n'.join(lines),
        color=color
    )
    embed.set_footer(text='Only vanitys from servers the bot is in are tracked')
    await message.reply(embed=embed)
