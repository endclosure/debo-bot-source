import discord


async def reply_embed(ctx, embed):
    container = discord.ui.Container(
        accent_color=embed.color.value if embed.color else 0xfdbbf5
    )

    heading = embed.title or (embed.author.name if embed.author else None)
    if heading:
        if embed.url:
            heading = f"[{heading}]({embed.url})"
        thumbnail = embed.thumbnail.url if embed.thumbnail else None
        if thumbnail:
            container.add_item(discord.ui.Section(
                discord.ui.TextDisplay(f"## {heading}"),
                accessory=discord.ui.Thumbnail(media=thumbnail),
            ))
        else:
            container.add_item(discord.ui.TextDisplay(f"## {heading}"))

    if embed.description:
        container.add_item(discord.ui.TextDisplay(embed.description))

    for field in embed.fields:
        container.add_item(discord.ui.TextDisplay(
            f"**{field.name}**\n{field.value}"
        ))

    if embed.image:
        container.add_item(discord.ui.MediaGallery().add_item(media=embed.image.url))

    if embed.timestamp:
        container.add_item(discord.ui.Separator())
        container.add_item(discord.ui.TextDisplay(
            f"-# {embed.timestamp.strftime('%Y-%m-%d %H:%M UTC')}"
        ))

    class SocialView(discord.ui.LayoutView):
        pass

    view = SocialView()
    view.add_item(container)
    return await ctx.reply(view=view)
