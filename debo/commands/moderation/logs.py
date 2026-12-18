import discord
import json
import os

DATA_FILE = './json/logs-data.json'

name = 'logs'
aliases = ['log']
description = 'Configure server logging channels'

LOG_TYPES = ['message', 'member', 'role', 'channel', 'invite', 'moderation', 'voice', 'emoji', 'sticker', 'integration', 'server', 'filter']

def load():
    return json.load(open(DATA_FILE)) if os.path.exists(DATA_FILE) else {'guilds': {}}

def save(d):
    with open(DATA_FILE, 'w') as f:
        json.dump(d, f, indent=2)

async def execute(ctx, *, args: str = ''):
    if not ctx.author.guild_permissions.manage_guild:
        return await ctx.reply('You need Manage Server permission!')

    parts = args.split()
    sub = parts[0].lower() if parts else None
    gid = str(ctx.guild.id)
    data = load()
    data.setdefault('guilds', {})

    if sub == 'set':

        if len(parts) < 3:
            return await ctx.reply(f'Usage: `;logs set <type> #channel` or `;logs set #channel all`\nTypes: `{"`; `".join(LOG_TYPES)}`; `all`')
        channel = ctx.message.channel_mentions[0] if ctx.message.channel_mentions else None
        if not channel:
            return await ctx.reply('Please mention a channel.')


        type_arg = parts[1].lower() if not parts[1].startswith('<#') else (parts[2].lower() if len(parts) > 2 else '')
        if type_arg == 'all':

            data['guilds'].setdefault(gid, {})
            for lt in LOG_TYPES:
                data['guilds'][gid][lt] = str(channel.id)
            save(data)
            ctx.bot.server_logs[gid] = data['guilds'][gid]
            embed = discord.Embed(color=0xfdbbf5)
            embed.set_author(name='All Log Channels Set')
            embed.add_field(name='Channel', value=channel.mention, inline=True)
            embed.add_field(name='Types', value=f'`{"`; `".join(LOG_TYPES)}`', inline=False)
            return await ctx.reply(embed=embed)

        log_type = type_arg
        if log_type not in LOG_TYPES:
            return await ctx.reply(f'Invalid log type. Choose from: `{"`; `".join(LOG_TYPES)}`; `all`')
        data['guilds'].setdefault(gid, {})[log_type] = str(channel.id)
        save(data)

        ctx.bot.server_logs[gid] = data['guilds'][gid]
        embed = discord.Embed(color=0xfdbbf5)
        embed.set_author(name='Log Channel Set')
        embed.add_field(name='Type', value=f'`{log_type}`', inline=True)
        embed.add_field(name='Channel', value=channel.mention, inline=True)
        return await ctx.reply(embed=embed)

    if sub == 'remove':
        if len(parts) < 2:
            return await ctx.reply('Usage: `;logs remove <type>`')
        log_type = parts[1].lower()
        guild_logs = data['guilds'].get(gid, {})
        if log_type not in guild_logs:
            return await ctx.reply(f'No log channel set for `{log_type}`.')
        del guild_logs[log_type]
        data['guilds'][gid] = guild_logs
        save(data)
        ctx.bot.server_logs[gid] = guild_logs
        return await ctx.reply(f'Removed log channel for `{log_type}`.')

    if sub == 'reset':
        data['guilds'].pop(gid, None)
        save(data)
        ctx.bot.server_logs.pop(gid, None)
        return await ctx.reply('Cleared all log channels for this server.')

    if sub == 'list' or sub is None:
        guild_logs = data['guilds'].get(gid, {})
        if not guild_logs:
            return await ctx.reply('No log channels configured. Use `;logs set <type> #channel` to set one.')
        lines = []
        for t in LOG_TYPES:
            if t in guild_logs:
                ch = ctx.guild.get_channel(int(guild_logs[t]))
                lines.append(f'`{t}` → {ch.mention if ch else f"<#{guild_logs[t]}> (deleted)"}')
        embed = discord.Embed(
            title='Log Channels',
            description='\n'.join(lines) or 'None configured.',
            color=0xfdbbf5
        )
        return await ctx.reply(embed=embed)

    embed = discord.Embed(
        title='Logs',
        description=(
            f'`;logs set <type> #channel`: Set a log channel\n'
            f'`;logs set #channel all`: Set **all** log types to one channel\n'
            f'`;logs remove <type>`: Remove a log channel\n'
            f'`;logs reset`: Clear all log channels\n'
            f'`;logs list`: View current log channels\n\n'
            f'**Types:** `{"`; `".join(LOG_TYPES)}`; `all`\n\n'
            '**Voice events:** join, leave, server mute, server deafen, '
            'mute, deafen'
        ),
        color=0xfdbbf5
    )
    await ctx.reply(embed=embed)
