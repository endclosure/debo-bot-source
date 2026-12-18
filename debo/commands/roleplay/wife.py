import discord
from commands.roleplay.common import RoleplayCard
import aiohttp

name = 'wife'
description = 'Claim someone as your wife'

async def execute(ctx, *, args: str = ''):
    target = ctx.message.mentions[0] if ctx.message.mentions else None
    async with aiohttp.ClientSession() as session:
        async with session.get('https://nekos.best/api/v2/wife', headers={'User-Agent': 'debo/1.0 (discord: endclosure)'}) as resp:
            data = await resp.json()
    embed = RoleplayCard()
    embed.set_image(url=data['results'][0]['url'])
    if target and target.id != ctx.author.id:
        embed.description = f'' + ctx.author.mention + ' claims ' + target.mention + ' as their wife'
        await ctx.reply(embed=embed)
    else:
        embed.description = f'' + ctx.author.mention + ' is looking for a wife'
        await ctx.reply(embed=embed)
