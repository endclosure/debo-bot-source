import discord
from discord.ext import commands
import json
import os

from security import is_owner

NAME = 'deboblacklist'
ALIASES = ['dblacklist']
DESCRIPTION = 'Blacklist or unblacklist a user from the bot (Bot Owner only)'

USER_BL_PATH = './json/user-blacklist.json'


def load_user_bl():
    if os.path.exists(USER_BL_PATH):
        with open(USER_BL_PATH) as f:
            return json.load(f)
    return []


def save_user_bl(data):
    with open(USER_BL_PATH, 'w') as f:
        json.dump(data, f, indent=2)


async def execute(ctx, *args):
    if not is_owner(ctx.author.id):
        return await ctx.reply('This command is restricted to bot owners only.')

    if not args:
        return await ctx.reply(
            '**Usage:** `;deboblacklist <userid>`\n'
            '**Example:** `;deboblacklist 123456789012345678`\n\n'
            'Running this on an already-blacklisted user will **remove** them from the blacklist.'
        )

    raw = args[0].strip('<@!> ')
    if not raw.isdigit():
        return await ctx.reply('Please provide a valid user ID.')

    target_id = raw
    bl = load_user_bl()
    existing = next((e for e in bl if e['id'] == target_id), None)

    if existing:
        bl.remove(existing)
        save_user_bl(bl)
        embed = discord.Embed(
            description=f'User `{target_id}` has been **removed** from the blacklist.',
            color=0x57f287
        )
        return await ctx.reply(embed=embed)
    else:
        tag = str(target_id)
        try:
            user = await ctx.bot.fetch_user(int(target_id))
            tag = str(user)
        except Exception:
            pass

        bl.append({'id': target_id, 'tag': tag})
        save_user_bl(bl)

        embed = discord.Embed(
            description=f'User `{tag}` (`{target_id}`) has been **added** to the blacklist.\nThey cannot use the bot, and if they invite it the bot will instantly leave.',
            color=0xed4245
        )
        await ctx.reply(embed=embed)


async def setup(bot):
    @bot.command(name=NAME, aliases=ALIASES, description=DESCRIPTION)
    async def _command(ctx, *args):
        await execute(ctx, *args)
