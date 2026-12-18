import discord

name = 'clearsnipe'
aliases = ['cs']
description = 'Clear the sniped messages in this channel'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    channel_id = str(message.channel.id)
    bot.snipes[channel_id] = []
    await message.reply('Cleared all sniped messages in this channel.')
