import discord
import re

name = 'emoji'
description = 'Emoji management commands'

EMOJI_RE = re.compile(r'<(a)?:(\w+):(\d+)>')

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    sub = parts[0].lower() if parts else None

    if sub == 'steal':
        if not message.author.guild_permissions.manage_expressions:
            return await message.reply('You need Manage Emojis and Stickers permission.')
        emoji_arg = parts[1] if len(parts) > 1 else None
        if not emoji_arg:
            return await message.reply('Provide an emoji to steal.')
        m = EMOJI_RE.match(emoji_arg)
        if not m:
            return await message.reply('Provide a valid custom emoji.')
        animated, default_name, eid = m.group(1), m.group(2), m.group(3)
        name_str = parts[2] if len(parts) > 2 else default_name
        ext = 'gif' if animated else 'png'
        url = f'https://cdn.discordapp.com/emojis/{eid}.{ext}'
        try:
            emoji = await message.guild.create_custom_emoji(name=name_str, image=await _fetch_bytes(url))
            return await message.reply(f'Stolen! {emoji} `:{emoji.name}:`')
        except Exception as e:
            return await message.reply(f'Failed to steal emoji: {e}')

    if sub == 'stealmany':
        if not message.author.guild_permissions.manage_expressions:
            return await message.reply('You need Manage Emojis and Stickers permission.')
        inp = ' '.join(parts[1:])
        matches = EMOJI_RE.findall(inp)
        if not matches:
            return await message.reply('Provide at least one custom emoji.')
        results = []
        for animated, ename, eid in matches:
            ext = 'gif' if animated else 'png'
            url = f'https://cdn.discordapp.com/emojis/{eid}.{ext}'
            try:
                emoji = await message.guild.create_custom_emoji(name=ename, image=await _fetch_bytes(url))
                results.append(f'✅ {emoji} `:{emoji.name}:`')
            except Exception as e:
                results.append(f'❌ `:{ename}:`: {e}')
        return await message.reply('\n'.join(results))

    if sub == 'removemany':
        if not message.author.guild_permissions.manage_expressions:
            return await message.reply('You need Manage Emojis and Stickers permission.')
        inp = ' '.join(parts[1:])
        matches = EMOJI_RE.findall(inp)
        if not matches:
            return await message.reply('Provide at least one custom emoji.')
        results = []
        for _, ename, eid in matches:
            emoji = discord.utils.get(message.guild.emojis, id=int(eid))
            if not emoji:
                results.append(f'❌ `:{ename}:`: not found in this server')
                continue
            try:
                await emoji.delete()
                results.append(f'✅ `:{ename}:` deleted')
            except Exception as e:
                results.append(f'❌ `:{ename}:`: {e}')
        return await message.reply('\n'.join(results))

    if sub == 'list':
        emojis = message.guild.emojis
        if not emojis:
            return await message.reply('This server has no custom emojis.')
        chunks, current = [], ''
        for emoji in emojis:
            s = f'{emoji} `:{emoji.name}:`  '
            if len(current) + len(s) > 1000:
                chunks.append(current)
                current = ''
            current += s
        if current:
            chunks.append(current)
        embed = discord.Embed(title=f'Emojis in {message.guild.name} ({len(emojis)})', color=0xfdbbf5)
        for chunk in chunks:
            embed.add_field(name='\u200b', value=chunk, inline=False)
        return await message.reply(embed=embed)

    await message.reply('Usage: `;emoji <steal|stealmany|removemany|list> [args]`')

async def _fetch_bytes(url):
    import aiohttp
    async with aiohttp.ClientSession() as s:
        async with s.get(url) as r:
            return await r.read()
