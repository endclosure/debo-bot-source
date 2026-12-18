from __future__ import annotations
import io
import importlib.util, os
import discord

_spec = importlib.util.spec_from_file_location('quote_renderer', os.path.join(os.path.dirname(__file__), 'quote_renderer.py'))
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
render_quote_card = _mod.render_quote_card

name = 'quote'
aliases = ['q']
description = 'Quote a message with a stylized card'


async def execute(ctx, *args):
    replied = ctx.message.reference
    if replied:
        try:
            ref_msg = await ctx.channel.fetch_message(replied.message_id)
            target = ref_msg.author
            text = ref_msg.content
        except Exception:
            return await ctx.reply('Could not fetch the replied message.')
    elif args:
        target = ctx.author
        text = ' '.join(args)
    else:
        return await ctx.reply('Reply to a message or provide text. Example: `;quote some text`')

    if not text:
        return await ctx.reply('That message has no text to quote.')

    avatar_url = target.display_avatar.replace(format='png', size=256).url

    async with ctx.typing():
        img, ext = await render_quote_card(
            avatar_url=avatar_url,
            quote=text,
            display_name=target.display_name,
            username=target.name,
        )

    await ctx.reply(file=discord.File(io.BytesIO(img), filename=f'quote.{ext}'))
