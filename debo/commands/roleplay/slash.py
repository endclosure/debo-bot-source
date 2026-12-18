import json
import os
import discord
from discord import app_commands
from commands.roleplay.common import RoleplayCard

SOCIAL_SLASH = {
    'hug', 'pat', 'slap', 'kiss', 'poke', 'bite', 'cuddle', 'feed', 'handhold',
    'handshake', 'highfive', 'peck', 'punch', 'stare', 'tickle', 'wave', 'wink',
    'yeet', 'baka', 'angry', 'cry', 'dance', 'facepalm', 'laugh', 'pout', 'thumbsup', 'blush'
}

SOCIAL_INTERACTIVE = {
    'hug', 'pat', 'slap', 'kiss', 'poke', 'bite', 'cuddle', 'feed',
    'handhold', 'handshake', 'highfive', 'peck', 'punch', 'stare',
    'tickle', 'wave', 'wink', 'yeet',
}

SOCIAL_PAST = {
    'hug': 'hugged', 'pat': 'patted', 'slap': 'slapped', 'kiss': 'kissed',
    'poke': 'poked', 'bite': 'bit', 'cuddle': 'cuddled', 'feed': 'fed',
    'handhold': 'held hands with', 'handshake': 'shook hands with',
    'highfive': 'high-fived', 'peck': 'pecked', 'punch': 'punched',
    'stare': 'stared at', 'tickle': 'tickled', 'wave': 'waved at',
    'wink': 'winked at', 'yeet': 'yeeted',
}

SOCIAL_SOLO = {
    'hug': 'gives everyone a big hug', 'pat': 'gives everyone gentle pats',
    'slap': 'slaps the air', 'kiss': 'blows kisses to everyone',
    'poke': 'pokes everyone', 'bite': 'bites the air',
    'cuddle': 'cuddles a pillow', 'feed': 'eats alone',
    'handhold': 'holds their own hand', 'handshake': 'shakes their own hand',
    'highfive': 'high-fives the air', 'peck': 'pecks the air',
    'punch': 'punches the air', 'stare': 'stares into the void',
    'tickle': 'tickles themselves', 'wave': 'waves at everyone',
    'wink': 'winks at everyone', 'yeet': 'yeets into the void',
    'angry': 'is angry', 'baka': 'calls everyone baka',
    'cry': 'is crying', 'dance': 'is dancing',
    'facepalm': 'facepalms', 'laugh': 'is laughing',
    'pout': 'is pouting', 'thumbsup': 'gives a thumbs up',
    'blush': 'is blushing',
}


class SocialBackView(discord.ui.View):
    def __init__(self, action, author_id, target_id):
        super().__init__()
        self.action = action
        self.author_id = author_id
        self.target_id = target_id
        self.past = SOCIAL_PAST.get(action, action + 'ed')
        button = discord.ui.Button(
            label=f'{action.capitalize()} Back',
            style=discord.ButtonStyle.primary,
            custom_id=f'{action}_back_{author_id}_{target_id}',
        )
        button.callback = self.callback
        self.add_item(button)

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.target_id:
            return await interaction.response.send_message(
                'Only the mentioned user can use this button.', ephemeral=True
            )
        import aiohttp
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f'https://nekos.best/api/v2/{self.action}',
                headers={'User-Agent': 'Debo/1.0 (discord: endclosure)'},
            ) as response:
                data = await response.json()
        embed = RoleplayCard()
        embed.description = f'<@{self.target_id}> {self.past} <@{self.author_id}> back!'
        embed.set_image(url=data['results'][0]['url'])
        await interaction.response.edit_message(view=None)
        await interaction.followup.send(embed=embed)


def make_social_slash(action):
    async def handler(interaction: discord.Interaction, user: discord.User = None):
        await interaction.response.defer()
        import aiohttp
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f'https://nekos.best/api/v2/{action}',
                headers={'User-Agent': 'Debo/1.0 (discord: endclosure)'},
            ) as response:
                data = await response.json()
        embed = RoleplayCard()
        embed.set_image(url=data['results'][0]['url'])
        author = interaction.user
        if user and user.id != author.id:
            past = SOCIAL_PAST.get(action, action + 'ed')
            if action in SOCIAL_INTERACTIVE:
                counts_path = './json/interaction-counts.json'
                counts = json.load(open(counts_path)) if os.path.exists(counts_path) else {}
                key = f'{author.id}_{user.id}_{action}'
                counts[key] = counts.get(key, 0) + 1
                json.dump(counts, open(counts_path, 'w'), indent=2)
                count = counts[key]
                embed.description = f'{author.mention} {past} {user.mention} {count} time{"s" if count > 1 else ""}'
                await interaction.followup.send(
                    embed=embed,
                    view=SocialBackView(action, author.id, user.id),
                )
            else:
                embed.description = f'{author.mention} {past} {user.mention}'
                await interaction.followup.send(embed=embed)
        else:
            embed.description = f'{author.mention} {SOCIAL_SOLO.get(action, f"does {action}")}'
            await interaction.followup.send(embed=embed)

    handler.__name__ = action
    return handler


def setup(bot):
    for action in SOCIAL_SLASH:
        command = app_commands.Command(
            name=action,
            description=f'{action.capitalize()} someone',
            callback=make_social_slash(action),
        )
        command.allowed_installs = app_commands.AppInstallationType(guild=True, user=True)
        command.allowed_contexts = app_commands.AppCommandContext(
            guild=True, dm_channel=True, private_channel=True
        )
        try:
            bot.tree.add_command(command)
        except Exception:
            pass
