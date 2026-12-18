import asyncio
import json
import os
import random
import re
import time

import discord

DATA_FILE = './json/giveaway-data.json'
BLACKLIST_FILE = './json/giveaway-blacklist.json'

_data_lock = asyncio.Lock()
_tasks = set()
_ending = set()


def load():
    try:
        with open(DATA_FILE, encoding='utf-8') as file:
            return json.load(file)
    except Exception:
        return {}


def save(data):
    try:
        folder = os.path.dirname(DATA_FILE)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(DATA_FILE, 'w', encoding='utf-8') as file:
            json.dump(data, file, indent=2)
    except Exception as error:
        print(f'[Giveaway] Failed to save data: {error}')


def load_blacklist():
    try:
        if os.path.exists(BLACKLIST_FILE):
            with open(BLACKLIST_FILE, encoding='utf-8') as file:
                return json.load(file)
    except Exception:
        pass
    return {}


def parse_duration(text):
    match = re.match(r'^(\d+)([smhd])$', text, re.IGNORECASE)
    if not match:
        return None
    value = int(match.group(1))
    return {
        's': value,
        'm': value * 60,
        'h': value * 3600,
        'd': value * 86400,
    }[match.group(2).lower()]


def _spawn(coro):
    task = asyncio.create_task(coro)
    _tasks.add(task)
    task.add_done_callback(_tasks.discard)
    return task


async def _remove_giveaway(message_id):
    async with _data_lock:
        data = load()
        data.pop(str(message_id), None)
        save(data)


async def end_giveaway(bot, giveaway):
    message_id = str(giveaway.get('messageId'))

    if message_id in _ending:
        return

    _ending.add(message_id)

    try:
        await _remove_giveaway(message_id)

        guild = bot.get_guild(int(giveaway['guildId']))
        if not guild:
            return

        channel = guild.get_channel(int(giveaway['channelId']))
        if not channel:
            return

        message = await channel.fetch_message(int(message_id))
        reaction = discord.utils.get(message.reactions, emoji='🎉')
        users = [user async for user in reaction.users()] if reaction else []

        blacklist = load_blacklist()
        guild_blacklist = blacklist.get(str(guild.id), [])
        participants = [
            user for user in users
            if not user.bot and str(user.id) not in guild_blacklist
        ]

        if not participants:
            embed = discord.Embed(
                title='Giveaway Ended',
                description=(
                    f'**Prize:** {giveaway["prize"]}\n'
                    '**Winners:** No valid entries'
                ),
                color=0xe74c3c,
            )
            await message.edit(embed=embed)
            return await channel.send('Giveaway ended with no participants.')

        winners = random.sample(
            participants,
            min(giveaway.get('winnersCount', 1), len(participants)),
        )
        mentions = ', '.join(winner.mention for winner in winners)

        embed = discord.Embed(
            title='Giveaway Ended',
            description=(
                f'**Prize:** {giveaway["prize"]}\n'
                f'**Winners:** {mentions}\n\n'
                'Congratulations!'
            ),
            color=0x27ae60,
        )
        await message.edit(embed=embed)
        await channel.send(
            f'Congratulations {mentions}! You won **{giveaway["prize"]}**!'
        )

        for winner in winners:
            try:
                await winner.send(
                    f'Congratulations! You won **{giveaway["prize"]}** '
                    f'in **{guild.name}**!'
                )
            except Exception:
                pass
    except Exception as error:
        print(f'[Giveaway] End error: {error}')
    finally:
        _ending.discard(message_id)


def restore_giveaways(bot):
    data = load()
    now = time.time()
    count = 0
    changed = False

    for message_id, giveaway in list(data.items()):
        if not isinstance(giveaway, dict) or 'endsAt' not in giveaway:
            data.pop(message_id, None)
            changed = True
            continue

        try:
            remaining = float(giveaway['endsAt']) / 1000 - now
        except (TypeError, ValueError):
            data.pop(message_id, None)
            changed = True
            continue

        if remaining <= 0:
            _spawn(end_giveaway(bot, giveaway))
        else:
            _spawn(_schedule_end(bot, giveaway, remaining))

        count += 1

    if changed:
        save(data)

    if count:
        print(f'[Giveaway] Resumed {count} active giveaway(s).')


async def _schedule_end(bot, giveaway, delay):
    try:
        await asyncio.sleep(delay)
        await end_giveaway(bot, giveaway)
    except asyncio.CancelledError:
        raise
    except Exception as error:
        print(f'[Giveaway] Scheduler error: {error}')


name = 'giveaway'
aliases = ['gstart']
description = 'Start a giveaway'


async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()

    if not message.author.guild_permissions.manage_messages:
        return await message.reply('You need the "Manage Messages" permission!')

    if parts and parts[0] == 'reroll':
        if len(parts) < 2:
            return await message.reply('Please provide the giveaway message ID!')

        try:
            target = await message.channel.fetch_message(int(parts[1]))
            reaction = discord.utils.get(target.reactions, emoji='🎉')
            users = [user async for user in reaction.users()] if reaction else []
            blacklist = load_blacklist()
            guild_blacklist = blacklist.get(str(message.guild.id), [])
            participants = [
                user for user in users
                if not user.bot and str(user.id) not in guild_blacklist
            ]

            if not participants:
                return await message.reply('No participants found.')

            winner = random.choice(participants)
            await message.channel.send(
                f'New winner: {winner.mention}! Congratulations!'
            )
        except Exception:
            await message.reply('Could not find that giveaway message.')

        return

    if len(parts) < 3:
        return await message.reply(
            'Usage: `;giveaway <duration> <winners> <prize>`\n'
            'Example: `;giveaway 1h 1 Discord Nitro`'
        )

    seconds = parse_duration(parts[0])
    if not seconds:
        return await message.reply('Invalid duration! Use: 10s, 5m, 1h, 2d')

    winners_count = int(parts[1]) if parts[1].isdigit() else 0
    if winners_count < 1:
        return await message.reply('Invalid number of winners!')

    prize = ' '.join(parts[2:])
    ends_at = int((time.time() + seconds) * 1000)

    embed = discord.Embed(title='🎉 GIVEAWAY 🎉', color=0xf39c12)
    embed.description = (
        f'**Prize:** {prize}\n'
        f'**Winners:** {winners_count}\n'
        f'**Hosted by:** {message.author.mention}\n\n'
        'React with 🎉 to enter!\n'
        f'Ends <t:{ends_at // 1000}:R>'
    )

    giveaway_message = await message.channel.send(embed=embed)
    await giveaway_message.add_reaction('🎉')

    giveaway = {
        'guildId': str(message.guild.id),
        'channelId': str(message.channel.id),
        'messageId': str(giveaway_message.id),
        'prize': prize,
        'winnersCount': winners_count,
        'hostId': str(message.author.id),
        'endsAt': ends_at,
    }

    async with _data_lock:
        data = load()
        data[str(giveaway_message.id)] = giveaway
        save(data)

    _spawn(_schedule_end(bot, giveaway, seconds))
