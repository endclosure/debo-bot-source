import discord, aiohttp
from datetime import datetime, timezone

NAME = 'litecoin'
ALIASES = ['ltc']
DESCRIPTION = 'View the current rates of Litecoin'

async def execute(ctx, *args):
    async with aiohttp.ClientSession() as s:
        async with s.get('https://api.coingecko.com/api/v3/simple/price?ids=litecoin&vs_currencies=usd,eur,gbp&include_24hr_change=true') as r:
            if r.status != 200:
                return await ctx.reply('Failed to fetch Litecoin price.')
            data = (await r.json())['litecoin']
    e = discord.Embed(title='Ł Litecoin (LTC)', color=0xa6a9aa, timestamp=datetime.now(timezone.utc))
    e.add_field(name='USD', value=f'${data["usd"]:,.2f}', inline=True)
    e.add_field(name='EUR', value=f'€{data["eur"]:,.2f}', inline=True)
    e.add_field(name='GBP', value=f'£{data["gbp"]:,.2f}', inline=True)
    change = data.get('usd_24h_change', 0)
    e.add_field(name='24h Change', value=f'{"🟢" if change >= 0 else "🔴"} {change:.2f}%', inline=True)
    await ctx.reply(embed=e)

async def setup(bot):
    from discord.ext import commands
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    @commands.guild_only()
    async def _command(ctx, input: str = None):
        await execute(ctx, *input.split() if input else [])
