import discord
import json
import os

DATA_FILE = './json/alias-data.json'

name = 'alias'
aliases = []
description = 'Create custom command shortcuts for your server'

def load():
    return json.load(open(DATA_FILE)) if os.path.exists(DATA_FILE) else {}

def save(d):
    with open(DATA_FILE, 'w') as f:
        json.dump(d, f, indent=2)

def get_guild(data, gid):
    if gid not in data:
        data[gid] = {}
    return data[gid]

async def execute(ctx, *, args: str = ''):
    parts = args.split()
    sub = parts[0].lower() if parts else None

    if not ctx.author.guild_permissions.manage_guild:
        return await ctx.reply('You need Manage Server permission!')

    data = load()
    gid = str(ctx.guild.id)
    guild_aliases = get_guild(data, gid)

    if sub == 'add':
        rest = parts[1:]
        if len(rest) < 2:
            return await ctx.reply('Usage: `;alias add <alias> <command>`\ne.g. `;alias add gg good game`')
        alias_name = rest[0].lower()
        command = ' '.join(rest[1:])
        if alias_name in guild_aliases:
            return await ctx.reply(f'Alias `{alias_name}` already exists. Use `;alias edit` to change it.')
        guild_aliases[alias_name] = command
        save(data)
        embed = discord.Embed(color=0xfdbbf5)
        embed.set_author(name='Alias Created')
        embed.add_field(name='Alias', value=f'`{alias_name}`', inline=True)
        embed.add_field(name='Command', value=f'`{command}`', inline=True)
        return await ctx.reply(embed=embed)

    if sub == 'remove':
        if len(parts) < 2:
            return await ctx.reply('Usage: `;alias remove <alias>`')
        alias_name = parts[1].lower()
        if alias_name not in guild_aliases:
            return await ctx.reply(f'No alias found for `{alias_name}`.')
        del guild_aliases[alias_name]
        save(data)
        return await ctx.reply(f'Removed alias `{alias_name}`.')

    if sub == 'edit':
        rest = parts[1:]
        if len(rest) < 2:
            return await ctx.reply('Usage: `;alias edit <alias> <new command>`')
        alias_name = rest[0].lower()
        command = ' '.join(rest[1:])
        if alias_name not in guild_aliases:
            return await ctx.reply(f'No alias found for `{alias_name}`.')
        guild_aliases[alias_name] = command
        save(data)
        embed = discord.Embed(color=0xfdbbf5)
        embed.set_author(name='Alias Updated')
        embed.add_field(name='Alias', value=f'`{alias_name}`', inline=True)
        embed.add_field(name='New Command', value=f'`{command}`', inline=True)
        return await ctx.reply(embed=embed)

    if sub == 'list':
        if not guild_aliases:
            return await ctx.reply('No aliases set up for this server.')
        lines = [f'`{a}` → `{c}`' for a, c in guild_aliases.items()]
        embed = discord.Embed(
            title=f'Aliases ({len(guild_aliases)})',
            description='\n'.join(lines)[:4000],
            color=0xfdbbf5
        )
        return await ctx.reply(embed=embed)

    embed = discord.Embed(
        title='Alias',
        description=(
            '`;alias add <alias> <command>`: Create an alias\n'
            '`;alias remove <alias>`: Delete an alias\n'
            '`;alias edit <alias> <new command>`: Edit an alias\n'
            '`;alias list`: View all aliases'
        ),
        color=0xfdbbf5
    )
    await ctx.reply(embed=embed)


async def handle_alias(message):
    """Call this from on_message to process aliases."""
    if message.author.bot or not message.guild:
        return False
    data = load()
    guild_aliases = data.get(str(message.guild.id), {})
    if not guild_aliases:
        return False

    from bot import get_active_prefix
    prefix = get_active_prefix(str(message.guild.id), message.author.id)
    if not message.content.startswith(prefix):
        return False

    invoked = message.content[len(prefix):].split()[0].lower()
    if invoked not in guild_aliases:
        return False

    command = guild_aliases[invoked]

    message.content = f'{prefix}{command}'
    await message.bot.process_commands(message)
    return True
