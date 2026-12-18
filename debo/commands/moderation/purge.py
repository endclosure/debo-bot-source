import discord
import asyncio

name = 'purge'
aliases = ['clear', 'clean']
description = 'Delete messages from the channel (1-100)'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    if not message.guild:
        return await message.reply('This command can only be used in a server!')
    if not message.author.guild_permissions.manage_messages:
        return await message.reply('You need Manage Messages permission!')
    parts = args.split() if args else []
    sub = parts[0].lower() if parts else None

    if sub == 'emojis':
        amount = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
        if not amount or amount < 1 or amount > 100:
            return await message.reply('Please provide a number between 1 and 100!')
        await message.delete()
        import re
        emoji_re = re.compile(r'<a?:\w+:\d+>|[\U0001F300-\U0001FAFF]')
        fetched = [m async for m in message.channel.history(limit=min(amount * 5, 100))]
        to_delete = [m for m in fetched if emoji_re.search(m.content)][:amount]
        await message.channel.delete_messages(to_delete)
        reply = await message.channel.send(embed=discord.Embed(color=0xfdbbf5, description=f'Deleted **{len(to_delete)}** message(s) containing emojis.'))
        await asyncio.sleep(5)
        await reply.delete()
        return

    if sub == 'files':
        amount = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
        if not amount or amount < 1 or amount > 100:
            return await message.reply('Please provide a number between 1 and 100!')
        await message.delete()
        fetched = [m async for m in message.channel.history(limit=min(amount * 5, 100))]
        to_delete = [m for m in fetched if m.attachments][:amount]
        await message.channel.delete_messages(to_delete)
        reply = await message.channel.send(embed=discord.Embed(color=0xfdbbf5, description=f'Deleted **{len(to_delete)}** message(s) containing files.'))
        await asyncio.sleep(5)
        await reply.delete()
        return

    if sub == 'reactions':
        amount = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
        if not amount or amount < 1 or amount > 100:
            return await message.reply('Please provide a number between 1 and 100!')
        await message.delete()
        cleared = 0
        async for msg in message.channel.history(limit=amount):
            if msg.reactions:
                await msg.clear_reactions()
                cleared += 1
        reply = await message.channel.send(embed=discord.Embed(color=0xfdbbf5, description=f'Cleared reactions from **{cleared}** message(s).'))
        await asyncio.sleep(5)
        await reply.delete()
        return

    amount = int(parts[0]) if parts and parts[0].isdigit() else 0
    if not amount or amount < 1 or amount > 100:
        return await message.reply('Please provide a number between 1 and 100!')
    await message.delete()
    total_deleted = 0
    while total_deleted < amount:
        remaining = min(amount - total_deleted, 100)
        deleted = await message.channel.purge(limit=remaining)
        total_deleted += len(deleted)
        if len(deleted) < remaining:
            break
        if total_deleted < amount:
            await asyncio.sleep(1)
    reply = await message.channel.send(embed=discord.Embed(title='Messages Purged', description=f'Successfully deleted {total_deleted} messages', color=0xfdbbf5))
    await asyncio.sleep(5)
    await reply.delete()
