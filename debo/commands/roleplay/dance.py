import discord
from commands.roleplay.common import RoleplayCard
import aiohttp

name = 'dance'
description = 'Dance with someone'

async def execute(ctx, *, args: str = ''):
    target = ctx.message.mentions[0] if ctx.message.mentions else None
    async with aiohttp.ClientSession() as session:
        async with session.get('https://nekos.best/api/v2/dance', headers={'User-Agent': 'debo/1.0 (discord: endclosure)'}) as resp:
            data = await resp.json()
    embed = RoleplayCard()
    embed.set_image(url=data['results'][0]['url'])
    if target and target.id != ctx.author.id:
        embed.description = f'' + ctx.author.mention + ' dances with ' + target.mention + ''
        await ctx.reply(embed=embed)
    else:
        embed.description = f'' + ctx.author.mention + ' is dancing'
        await ctx.reply(embed=embed)
