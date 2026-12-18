import discord
import json
import os
import asyncio

DATA_FILE = './json/autonuke-data.json'

def load():
    return json.load(open(DATA_FILE)) if os.path.exists(DATA_FILE) else {}

def save(d):
    with open(DATA_FILE, 'w') as f:
        json.dump(d, f, indent=2)

_active_nukes = {}

name = 'autonuke'
description = 'Auto-nuke a channel on a set interval. Usage: ;autonuke <1m-24h> | ;autonuke stop'

async def nuke_channel(channel, user_id, bot):
    overwrites = channel.overwrites
    try:
        new_channel = await channel.clone(name=channel.name, topic=channel.topic, reason='Autonuke')
        await new_channel.edit(position=channel.position)
        await channel.delete()
        embed = discord.Embed(title='Channel Nuked', description='This channel has been automatically nuked and recreated.', color=0xfdbbf5)
        embed.add_field(name='Nuked by', value=f'<@{user_id}>', inline=True)
        embed.add_field(name='Previous Messages', value='All deleted', inline=True)
        embed.set_image(url='https://media.giphy.com/media/HhTXt43pk1I1W/giphy.gif')
        await new_channel.send(embed=embed)
        return new_channel
    except Exception:
        return None

def initialize_autonuke_system(bot):
    data = load()
    for channel_id, nuke_data in list(data.items()):
        channel = bot.get_channel(int(channel_id))
        if not channel:
            continue
        ms = nuke_data['ms']
        user_id = nuke_data['userId']
        asyncio.get_event_loop().create_task(_run_autonuke(bot, channel_id, ms, user_id))

async def _run_autonuke(bot, channel_id, ms, user_id):
    current_id = channel_id
    while True:
        await asyncio.sleep(ms / 1000)
        data = load()
        if current_id not in data:
            break
        channel = bot.get_channel(int(current_id))
        if not channel:
            del data[current_id]
            save(data)
            break
        new_channel = await nuke_channel(channel, user_id, bot)
        if new_channel:
            del data[current_id]
            data[str(new_channel.id)] = {'ms': ms, 'userId': user_id, 'startedAt': int(__import__('time').time() * 1000)}
            save(data)
            _active_nukes[str(new_channel.id)] = True
            if current_id in _active_nukes:
                del _active_nukes[current_id]
            current_id = str(new_channel.id)

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.guild:
        return await message.reply('This command can only be used in a server!')
    if not message.author.guild_permissions.manage_channels:
        return await message.reply('You need the Manage Channels permission!')
    inp = parts[0].lower() if parts else None
    if inp == 'remaining':
        data = load()
        nd = data.get(str(message.channel.id))
        if not nd or str(message.channel.id) not in _active_nukes:
            return await message.reply('There is no active auto-nuke on this channel.')
        import time
        elapsed = time.time() * 1000 - nd.get('startedAt', time.time() * 1000)
        remaining = max(0, nd['ms'] - (elapsed % nd['ms']))
        secs = int(remaining / 1000)
        mins = secs // 60
        hrs = mins // 60
        display = f'{hrs}h {mins % 60}m {secs % 60}s' if hrs > 0 else f'{mins}m {secs % 60}s' if mins > 0 else f'{secs}s'
        return await message.reply(f'Next nuke in **{display}**')
    if inp == 'stop':
        cid = str(message.channel.id)
        if cid not in _active_nukes:
            return await message.reply('There is no active auto-nuke on this channel.')
        del _active_nukes[cid]
        data = load()
        data.pop(cid, None)
        save(data)
        return await message.reply('Auto-nuke has been stopped for this channel.')
    import re
    m = re.match(r'^(\d+)([mh])$', inp or '')
    if not m:
        return await message.reply('Usage: `;autonuke <1m-24h>` or `;autonuke stop`')
    value, unit = int(m.group(1)), m.group(2)
    if unit == 'm':
        if value < 1 or value > 1440:
            return await message.reply('Minutes must be between 1m and 1440m (24h).')
        ms = value * 60 * 1000
    else:
        if value < 1 or value > 24:
            return await message.reply('Hours must be between 1h and 24h.')
        ms = value * 60 * 60 * 1000
    cid = str(message.channel.id)
    _active_nukes[cid] = True
    import time
    data = load()
    data[cid] = {'ms': ms, 'userId': str(message.author.id), 'startedAt': int(time.time() * 1000)}
    save(data)
    display = f'{value}m' if unit == 'm' else f'{value}h'
    await message.reply(f'Auto-nuke set! This channel will be nuked every **{display}**.')
    asyncio.get_event_loop().create_task(_run_autonuke(bot, cid, ms, str(message.author.id)))
