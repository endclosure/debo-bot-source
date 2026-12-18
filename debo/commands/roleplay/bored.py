import discord
from commands.roleplay.common import RoleplayCard
import aiohttp

name = 'bored'
description = 'Show a bored gif'

async def execute(ctx, *, args: str = ''):
    async with aiohttp.ClientSession() as session:
        async with session.get('https://nekos.best/api/v2/bored', headers={'User-Agent': 'debo/1.0 (discord: endclosure)'}) as resp:
            data = await resp.json()
    embed = RoleplayCard()
    embed.description = f'' + ctx.author.mention + ' is bored'
    embed.set_image(url=data['results'][0]['url'])
    await ctx.reply(embed=embed)
