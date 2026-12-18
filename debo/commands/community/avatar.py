import discord

name = 'avatar'
aliases = ['av', 'pfp']
description = 'Display a user avatar'

async def execute(ctx, member: discord.Member = None):
    user = member or ctx.author
    embed = discord.Embed(color=0xfdbbf5)
    embed.set_author(name=f"{user.name}'s Avatar")
    embed.set_image(url=user.display_avatar.url)
    embed.description = f'[Open avatar]({user.display_avatar.url})'
    await ctx.reply(embed=embed)
