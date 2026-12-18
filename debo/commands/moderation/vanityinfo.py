import discord
import json
import os
import re

DATA_FILE = './json/embed-color-data.json'

def get_embed_color(guild_id):
    if os.path.exists(DATA_FILE):
        data = json.load(open(DATA_FILE))
        hex_color = data.get('guilds', {}).get(str(guild_id), '#fdbbf5')
    else:
        hex_color = '#fdbbf5'
    return int(hex_color.lstrip('#'), 16)

name = 'vanityinfo'
description = 'Shows info about a server with a given vanity URL'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    code = re.sub(r'discord\.gg/', '', parts[0], flags=re.IGNORECASE).strip() if parts else None
    if not code:
        return await message.reply('Usage: `,vanityinfo <vanity>`')

    color = get_embed_color(message.guild.id if message.guild else None)

    try:
        invite = await bot.fetch_invite(code)
    except Exception:
        return await message.reply(f'Could not find a server with vanity `{code}`. It may be taken or unavailable.')

    guild = invite.guild
    if not guild:
        return await message.reply('No guild info available for that vanity.')

    embed = discord.Embed(title=guild.name, color=color)
    embed.set_thumbnail(url=str(guild.icon.url) if guild.icon else None)
    embed.add_field(name='Vanity', value=f'discord.gg/{code}', inline=True)
    embed.add_field(name='Members', value=f'{invite.approximate_member_count:,}' if invite.approximate_member_count else 'N/A', inline=True)
    embed.add_field(name='Online', value=f'{invite.approximate_presence_count:,}' if invite.approximate_presence_count else 'N/A', inline=True)
    embed.add_field(name='Server ID', value=str(guild.id), inline=True)
    embed.add_field(name='Verification Level', value=str(guild.verification_level), inline=True)
    embed.add_field(name='Description', value=guild.description or 'None', inline=False)
    if guild.splash:
        embed.set_image(url=guild.splash_url)
    embed.timestamp = discord.utils.utcnow()

    await message.reply(embed=embed)
