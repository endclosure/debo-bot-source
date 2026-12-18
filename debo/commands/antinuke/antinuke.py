import asyncio
import json
import os
import re
import time
from datetime import datetime, timezone

import discord
from discord.ext import commands

NAME = 'antinuke'
ALIASES = []
DESCRIPTION = 'Configure anti-nuke protection for this server'

DATA_FILE = './json/antinuke-settings.json'
PINK = 0xFDBBF5
WINDOW = 60

DEFAULT_THRESHOLDS = {
    'ban': 3,
    'kick': 3,
    'anti_bot': 1,
    'role_create': 3,
    'role_delete': 3,
    'server_update': 1,
    'channel_create': 3,
    'channel_delete': 3,
    'webhook_create': 3,
}

THRESHOLD_LABELS = {
    'ban': 'Bans',
    'kick': 'Kicks',
    'anti_bot': 'Bot additions',
    'role_create': 'Role creations',
    'role_delete': 'Role deletions',
    'server_update': 'Server updates',
    'channel_create': 'Channel creations',
    'channel_delete': 'Channel deletions',
    'webhook_create': 'Webhook creations',
}

_actions = {}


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
        print(f'[AntiNuke] Failed to save settings: {error}')


def _default_settings():
    return {
        'enabled': False,
        'action': 'ban',
        'whitelist': [],
        'thresholds': dict(DEFAULT_THRESHOLDS),
        'log_channel': None,
    }


def get_settings(guild_id):
    data = load()
    stored = data.get(str(guild_id)) or {}
    settings = _default_settings()
    settings.update({key: value for key, value in stored.items() if key != 'thresholds'})
    settings['thresholds'] = {**DEFAULT_THRESHOLDS, **(stored.get('thresholds') or {})}
    settings['whitelist'] = [str(item) for item in (stored.get('whitelist') or [])]
    settings['action'] = str(settings.get('action') or 'ban').lower()
    if settings['action'] in ('remove_roles', 'remove-roles', 'removeroles'):
        settings['action'] = 'removeroles'
    return settings, data


def _format_whitelist(guild, whitelist):
    entries = []
    for item in whitelist:
        try:
            item_id = int(item)
        except (TypeError, ValueError):
            entries.append(f'`{item}`')
            continue

        role = guild.get_role(item_id) if guild else None
        member = guild.get_member(item_id) if guild else None
        if role:
            entries.append(role.mention)
        elif member:
            entries.append(member.mention)
        else:
            entries.append(f'`{item}`')

    return ', '.join(entries) or 'None'


def _settings_embed(guild, settings, note=None):
    embed = discord.Embed(
        title='Anti-Nuke Settings',
        color=PINK,
        timestamp=datetime.now(timezone.utc),
    )

    if note:
        embed.description = note

    embed.add_field(
        name='Status',
        value='Enabled' if settings.get('enabled') else 'Disabled',
        inline=True,
    )
    embed.add_field(
        name='Punishment',
        value=str(settings.get('action', 'ban')).replace('removeroles', 'Remove Roles').title(),
        inline=True,
    )

    channel = None
    if settings.get('log_channel'):
        try:
            channel = guild.get_channel(int(settings['log_channel']))
        except (TypeError, ValueError):
            channel = None
    embed.add_field(
        name='Log Channel',
        value=channel.mention if channel else 'Not set',
        inline=True,
    )

    whitelist = _format_whitelist(guild, settings.get('whitelist') or [])
    embed.add_field(
        name='Whitelisted',
        value=whitelist[:1024],
        inline=False,
    )

    thresholds = settings.get('thresholds') or DEFAULT_THRESHOLDS
    lines = [
        f'**{THRESHOLD_LABELS.get(key, key.replace("_", " ").title())}** > `{value}`'
        for key, value in thresholds.items()
    ]
    embed.add_field(
        name=f'Thresholds (per {WINDOW}s)',
        value='\n'.join(lines)[:1024],
        inline=False,
    )

    return embed


def _is_immune(guild, user, settings):
    if user is None:
        return True

    user_id = getattr(user, 'id', user)
    if user_id == guild.owner_id:
        return True
    if guild.me and user_id == guild.me.id:
        return True
    if str(user_id) in settings['whitelist']:
        return True

    member = guild.get_member(user_id)
    if member:
        if any(str(role.id) in settings['whitelist'] for role in member.roles):
            return True

    return False


async def _find_executor(guild, action, target_id=None):
    await asyncio.sleep(0.8)

    for _ in range(3):
        try:
            async for entry in guild.audit_logs(limit=10, action=action):
                if target_id is not None:
                    target = getattr(entry, 'target', None)
                    if getattr(target, 'id', None) != target_id:
                        continue

                age = (datetime.now(timezone.utc) - entry.created_at).total_seconds()
                if age <= 60:
                    return entry.user
        except (discord.Forbidden, discord.HTTPException):
            return None
        except Exception:
            return None

        await asyncio.sleep(0.7)

    return None


def _threshold_reached(guild_id, action_key, limit):
    now = time.time()
    guild_actions = _actions.setdefault(str(guild_id), {})
    recent = [stamp for stamp in guild_actions.get(action_key, []) if now - stamp < WINDOW]
    recent.append(now)
    guild_actions[action_key] = recent

    try:
        limit = max(1, int(limit))
    except (TypeError, ValueError):
        limit = DEFAULT_THRESHOLDS.get(action_key, 3)

    return len(recent) >= limit


def _reset_counter(guild_id, action_key):
    _actions.setdefault(str(guild_id), {})[action_key] = []


async def _send_log(guild, settings, executor, label, details, punishment):
    channel_id = settings.get('log_channel')
    if not channel_id:
        return

    try:
        channel = guild.get_channel(int(channel_id))
    except (TypeError, ValueError):
        channel = None

    if channel is None:
        return

    embed = discord.Embed(
        title='Anti-Nuke Triggered',
        color=0xEF4444,
        timestamp=datetime.now(timezone.utc),
    )
    embed.add_field(name='Trigger', value=label, inline=True)
    embed.add_field(
        name='User',
        value=f'{executor} (`{executor.id}`)' if executor else 'Unknown',
        inline=True,
    )
    embed.add_field(name='Punishment', value=punishment, inline=True)
    if details:
        embed.add_field(name='Details', value=details[:1024], inline=False)

    try:
        await channel.send(embed=embed)
    except Exception:
        pass


async def _punish(guild, executor, settings, label, details):
    action = settings.get('action', 'ban')
    reason = f'Anti-nuke: {label}'

    member = guild.get_member(executor.id)
    if member is None:
        try:
            member = await guild.fetch_member(executor.id)
        except Exception:
            member = None

    try:
        if action == 'kick':
            if member is None:
                raise RuntimeError('member is no longer in the server')
            await member.kick(reason=reason)
            punishment = 'Kicked'
        elif action == 'removeroles':
            if member is None:
                raise RuntimeError('member is no longer in the server')
            await member.edit(roles=[], reason=reason)
            punishment = 'Roles removed'
        else:
            await guild.ban(executor, reason=reason, delete_message_days=0)
            punishment = 'Banned'
    except Exception as error:
        punishment = 'Failed'
        print(f'[AntiNuke] Failed to punish {executor}: {error}')

    await _send_log(guild, settings, executor, label, details, punishment)


async def _handle(guild, action_key, audit_action, target_id, label, details, executor=None):
    settings, _ = get_settings(guild.id)
    if not settings.get('enabled'):
        return

    if executor is None:
        executor = await _find_executor(guild, audit_action, target_id)

    if executor is None or _is_immune(guild, executor, settings):
        return

    limit = settings['thresholds'].get(action_key, DEFAULT_THRESHOLDS.get(action_key, 3))
    if not _threshold_reached(guild.id, action_key, limit):
        return

    _reset_counter(guild.id, action_key)
    await _punish(guild, executor, settings, label, details)


async def on_member_ban(guild, user):
    await _handle(
        guild,
        'ban',
        discord.AuditLogAction.ban,
        user.id,
        'Mass ban',
        f'{user} (`{user.id}`) was banned',
    )


async def on_member_remove(member):
    guild = member.guild
    settings, _ = get_settings(guild.id)
    if not settings.get('enabled'):
        return

    executor = await _find_executor(guild, discord.AuditLogAction.kick, member.id)
    if executor is None:
        return

    await _handle(
        guild,
        'kick',
        discord.AuditLogAction.kick,
        member.id,
        'Mass kick',
        f'{member} (`{member.id}`) was kicked',
        executor=executor,
    )


async def on_member_join(member):
    if not member.bot:
        return

    guild = member.guild

    if guild.me and member.id == guild.me.id:
        return

    settings, _ = get_settings(guild.id)
    if not settings.get('enabled'):
        return

    executor = await _find_executor(guild, discord.AuditLogAction.bot_add, member.id)
    if executor is None or _is_immune(guild, executor, settings):
        return

    limit = settings['thresholds'].get('anti_bot', DEFAULT_THRESHOLDS['anti_bot'])
    if not _threshold_reached(guild.id, 'anti_bot', limit):
        return

    _reset_counter(guild.id, 'anti_bot')

    try:
        await member.kick(reason='Anti-nuke: unauthorized bot')
    except Exception as error:
        print(f'[AntiNuke] Failed to kick unauthorized bot {member}: {error}')

    await _punish(
        guild,
        executor,
        settings,
        'Unauthorized bot',
        f'{member} (`{member.id}`) was added by {executor}',
    )


async def on_guild_channel_create(channel):
    if not getattr(channel, 'guild', None):
        return
    await _handle(
        channel.guild,
        'channel_create',
        discord.AuditLogAction.channel_create,
        channel.id,
        'Channel create',
        f'#{channel.name} (`{channel.id}`) was created',
    )


async def on_guild_channel_delete(channel):
    if not getattr(channel, 'guild', None):
        return
    await _handle(
        channel.guild,
        'channel_delete',
        discord.AuditLogAction.channel_delete,
        channel.id,
        'Channel delete',
        f'#{channel.name} (`{channel.id}`) was deleted',
    )


async def on_guild_role_create(role):
    await _handle(
        role.guild,
        'role_create',
        discord.AuditLogAction.role_create,
        role.id,
        'Role create',
        f'{role.name} (`{role.id}`) was created',
    )


async def on_guild_role_delete(role):
    await _handle(
        role.guild,
        'role_delete',
        discord.AuditLogAction.role_delete,
        role.id,
        'Role delete',
        f'{role.name} (`{role.id}`) was deleted',
    )


async def on_guild_update(before, after):
    await _handle(
        after,
        'server_update',
        discord.AuditLogAction.guild_update,
        None,
        'Server update',
        f'**{after.name}** (`{after.id}`) was updated',
    )


async def on_webhooks_update(channel):
    if not getattr(channel, 'guild', None):
        return
    await _handle(
        channel.guild,
        'webhook_create',
        discord.AuditLogAction.webhook_create,
        None,
        'Webhook create',
        f'A webhook was created or updated in {channel.mention}',
    )


def _extract_id(parts, ctx):
    text = ' '.join(parts)

    for pattern in (r'<@!?(\d+)>', r'<@&(\d+)>', r'<#(\d+)>'):
        match = re.search(pattern, text)
        if match:
            return int(match.group(1))

    message = getattr(ctx, 'message', None)
    if message is not None:
        for attribute in ('mentions', 'role_mentions', 'channel_mentions'):
            values = getattr(message, attribute, None) or []
            if values:
                return values[0].id

    for part in parts:
        if part.isdigit():
            return int(part)

    return None


def _extract_channel_id(parts, ctx):
    text = ' '.join(parts)

    match = re.search(r'<#(\d+)>', text)
    if match:
        return int(match.group(1))

    message = getattr(ctx, 'message', None)
    if message is not None:
        channels = getattr(message, 'channel_mentions', None) or []
        if channels:
            return channels[0].id

    for part in parts:
        if part.isdigit():
            return int(part)

    return None


async def execute(ctx, *args):
    if ctx.guild is None:
        return await ctx.reply('This command can only be used in a server.')

    if not ctx.author.guild_permissions.administrator:
        return await ctx.reply('You need **Administrator** permission to use this command.')

    parts = [part for part in args if part]
    sub = parts[0].lower() if parts else None
    settings, data = get_settings(ctx.guild.id)
    guild_id = str(ctx.guild.id)

    def persist():
        data[guild_id] = settings
        save(data)

    if sub in (None, 'view', 'settings', 'status'):
        return await ctx.reply(embed=_settings_embed(ctx.guild, settings))

    if sub in ('enable', 'on'):
        settings['enabled'] = True
        persist()
        note = 'Anti-nuke protection **enabled**.'
        if ctx.guild.me and not ctx.guild.me.guild_permissions.view_audit_log:
            note += (
                '\n\n**Warning:** I need the **View Audit Log** permission '
                'to detect nukes.'
            )
        return await ctx.reply(embed=_settings_embed(ctx.guild, settings, note))

    if sub in ('disable', 'off'):
        settings['enabled'] = False
        persist()
        return await ctx.reply(
            embed=_settings_embed(ctx.guild, settings, 'Anti-nuke protection **disabled**.')
        )

    if sub == 'action':
        action = parts[1].lower() if len(parts) > 1 else None
        if action in ('remove_roles', 'remove-roles', 'removeroles'):
            action = 'removeroles'
        if action not in ('ban', 'kick', 'removeroles'):
            return await ctx.reply('Usage: `antinuke action <ban|kick|removeRoles>`')

        settings['action'] = action
        persist()
        return await ctx.reply(
            embed=_settings_embed(ctx.guild, settings, f'Punishment set to **{action}**.')
        )

    if sub in ('threshold', 'thresholds'):
        if len(parts) < 3:
            lines = '\n'.join(
                f'`{key}`: {value}' for key, value in settings['thresholds'].items()
            )
            return await ctx.reply(
                f'**Anti-nuke thresholds**\n{lines}\n\n'
                'Usage: `antinuke threshold <action> <limit>`'
            )

        key = parts[1].lower()
        if key not in DEFAULT_THRESHOLDS:
            return await ctx.reply(
                f'Unknown action. Valid actions: `{", ".join(DEFAULT_THRESHOLDS)}`'
            )

        if not parts[2].isdigit() or int(parts[2]) < 1:
            return await ctx.reply('Usage: `antinuke threshold <action> <limit>`')

        settings['thresholds'][key] = int(parts[2])
        persist()
        return await ctx.reply(
            embed=_settings_embed(
                ctx.guild,
                settings,
                f'Threshold for **{key}** set to **{parts[2]}** per {WINDOW}s.',
            )
        )

    if sub in ('whitelist', 'unwhitelist', 'wl'):
        remove = sub == 'unwhitelist'
        target_parts = parts[1:]

        if target_parts:
            option = target_parts[0].lower()
            if option in ('remove', 'delete', 'del', 'rm'):
                remove = True
                target_parts = target_parts[1:]
            elif option in ('add', 'create'):
                target_parts = target_parts[1:]

        target = _extract_id(target_parts, ctx)

        if target is None:
            return await ctx.reply('Usage: `antinuke whitelist <@user|@role|ID>`')

        target = str(target)

        if remove:
            if target not in settings['whitelist']:
                return await ctx.reply('That user or role is not whitelisted.')

            settings['whitelist'].remove(target)
            persist()
            return await ctx.reply(
                embed=_settings_embed(
                    ctx.guild, settings, f'Removed `{target}` from the whitelist.'
                )
            )

        if target in settings['whitelist']:
            return await ctx.reply('That user or role is already whitelisted.')

        settings['whitelist'].append(target)
        persist()
        return await ctx.reply(
            embed=_settings_embed(
                ctx.guild, settings, f'Added `{target}` to the whitelist.'
            )
        )

    if sub in ('logchannel', 'logs', 'log'):
        if len(parts) > 1 and parts[1].lower() in ('none', 'off', 'clear', 'reset'):
            settings['log_channel'] = None
            persist()
            return await ctx.reply(
                embed=_settings_embed(ctx.guild, settings, 'Log channel cleared.')
            )

        channel_id = _extract_channel_id(parts[1:], ctx)
        if channel_id is None:
            return await ctx.reply('Usage: `antinuke logchannel <#channel|ID>`')

        channel = ctx.guild.get_channel(channel_id)
        if channel is None:
            return await ctx.reply('I could not find that channel.')

        settings['log_channel'] = str(channel_id)
        persist()
        return await ctx.reply(
            embed=_settings_embed(
                ctx.guild, settings, f'Log channel set to {channel.mention}.'
            )
        )

    return await ctx.reply(
        'Usage: `antinuke <enable|disable|action|threshold|whitelist|unwhitelist|logchannel>`'
    )


async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, input: str = None):
        await execute(ctx, *(input.split() if input else []))

    listeners = {
        'on_member_ban': on_member_ban,
        'on_member_remove': on_member_remove,
        'on_member_join': on_member_join,
        'on_guild_channel_create': on_guild_channel_create,
        'on_guild_channel_delete': on_guild_channel_delete,
        'on_guild_role_create': on_guild_role_create,
        'on_guild_role_delete': on_guild_role_delete,
        'on_guild_update': on_guild_update,
        'on_webhooks_update': on_webhooks_update,
    }

    registered = getattr(bot, '_antinuke_listeners', set())
    for event_name, listener in listeners.items():
        key = (event_name, listener.__name__)
        if key in registered:
            continue
        bot.add_listener(listener, event_name)
        registered.add(key)
    bot._antinuke_listeners = registered
