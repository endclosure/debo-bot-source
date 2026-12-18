import discord
from commands.roleplay.common import RoleplayCard
import aiohttp

name = 'yawn'
description = 'Show a yawning gif'

async def execute(ctx, *, args: str = ''):
    async with aiohttp.ClientSession() as session:
        async with session.get('https://nekos.best/api/v2/yawn', headers={'User-Agent': 'debo/1.0 (discord: endclosure)'}) as resp:
            data = await resp.json()
    embed = RoleplayCard()
    embed.description = f'' + ctx.author.mention + ' is yawning'
    embed.set_image(url=data['results'][0]['url'])
    await ctx.reply(embed=embed)
