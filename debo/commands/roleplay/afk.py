import discord
from commands.roleplay.common import RoleplayCard
import aiohttp

name = 'afk'
description = 'Go AFK with an optional reason'

async def execute(ctx, *, reason: str = 'AFK'):
    ctx.bot.afk_users[str(ctx.author.id)] = {'reason': reason, 'time': discord.utils.utcnow().timestamp()}
    async with aiohttp.ClientSession() as session:
        async with session.get('https://nekos.best/api/v2/sleep', headers={'User-Agent': 'debo/1.0 (discord: endclosure)'}) as resp:
            data = await resp.json()
    embed = RoleplayCard()
    embed.description = f'{ctx.author.mention} is now AFK: **{reason}**'
    embed.set_image(url=data['results'][0]['url'])
    await ctx.reply(embed=embed)
