import discord
import json
import os
from security import is_owner

NAME = 'debounblacklist'
ALIASES = ['debunlacklist']
DESCRIPTION = 'Remove a user from the bot blacklist (Bot Owner only)'

USER_BL_PATH = './json/user-blacklist.json'


async def execute(ctx, *args):
    if not is_owner(ctx.author.id):
        return await ctx.reply('This command is restricted to bot owners only.')

    if not args:
        return await ctx.reply('**Usage:** `;deboblacklist <userid>`')

    raw = args[0].strip('<@!> ')
    if not raw.isdigit():
        return await ctx.reply('Please provide a valid user ID.')

    bl = json.load(open(USER_BL_PATH)) if os.path.exists(USER_BL_PATH) else []
    entry = next((e for e in bl if e['id'] == raw), None)

    if not entry:
        return await ctx.reply(f'User `{raw}` is not blacklisted.')

    bl.remove(entry)
    with open(USER_BL_PATH, 'w') as f:
        json.dump(bl, f, indent=2)

    embed = discord.Embed(
        description=f'User `{entry.get("tag", raw)}` (`{raw}`) has been **removed** from the blacklist.',
        color=0x57f287
    )
    await ctx.reply(embed=embed)


async def setup(bot):
    @bot.command(name=NAME, aliases=ALIASES, description=DESCRIPTION)
    async def _command(ctx, *args):
        await execute(ctx, *args)
