import discord
from commands.roleplay.common import RoleplayCard
import aiohttp
import json
import os

COUNTS_FILE = './interaction-counts.json'

def _count(author_id, target_id, action):
    data = json.load(open(COUNTS_FILE)) if os.path.exists(COUNTS_FILE) else {}
    key = f'{author_id}_{target_id}_{action}'
    data[key] = data.get(key, 0) + 1
    json.dump(data, open(COUNTS_FILE, 'w'), indent=2)
    return data[key]

name = 'stare'
description = 'Stare at someone'

class _BackView(discord.ui.View):
    def __init__(self, action, label, style, author_id, target_id):
        super().__init__()
        self.action = action
        self.author_id = author_id
        self.target_id = target_id
        btn = discord.ui.Button(label=label, style=style, custom_id=f'{action}_back_{author_id}_{target_id}')
        btn.callback = self.callback
        self.add_item(btn)

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.target_id:
            return await interaction.response.send_message('Only the mentioned user can use this button.', ephemeral=True)
        async with aiohttp.ClientSession() as session:
            async with session.get(f'https://nekos.best/api/v2/{self.action}', headers={'User-Agent': 'debo/1.0 (discord: endclosure)'}) as resp:
                data = await resp.json()
        embed = RoleplayCard()
        embed.description = f'' + f'<@{self.target_id}>' + ' stared at ' + f'<@{self.author_id}>' + ' back!'
        embed.set_image(url=data['results'][0]['url'])
        await interaction.response.edit_message(view=None)
        await interaction.followup.send(embed=embed)

async def execute(ctx, *, args: str = ''):
    target = ctx.message.mentions[0] if ctx.message.mentions else None
    async with aiohttp.ClientSession() as session:
        async with session.get('https://nekos.best/api/v2/stare', headers={'User-Agent': 'debo/1.0 (discord: endclosure)'}) as resp:
            data = await resp.json()
    embed = RoleplayCard()
    embed.set_image(url=data['results'][0]['url'])
    if target and target.id != ctx.author.id:
        count = _count(ctx.author.id, target.id, 'stare')
        embed.description = f'' + ctx.author.mention + ' stared at ' + target.mention + ' ' + str(count) + ' time' + ('s' if count > 1 else '') + ''
        await ctx.reply(embed=embed, view=_BackView('stare', 'Stare Back', discord.ButtonStyle.secondary, ctx.author.id, target.id))
    elif target:
        embed.description = f'' + ctx.author.mention + ' stares at themselves'
        await ctx.reply(embed=embed)
    else:
        embed.description = f'' + ctx.author.mention + ' stares into the void'
        await ctx.reply(embed=embed)
