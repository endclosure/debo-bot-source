import discord


PINK = 0xFDBBF5


def make_embed(bot, title, description):
    embed = discord.Embed(title=title, description=description, color=PINK)
    if bot.user:
        embed.set_thumbnail(url=bot.user.display_avatar.url)
    return embed
