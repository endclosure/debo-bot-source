import discord, aiohttp
from datetime import datetime, timezone

NAME = 'ethereumgas'
ALIASES = []
DESCRIPTION = 'Get current Ethereum gas prices'

async def execute(ctx, *args):
    async with aiohttp.ClientSession() as s:
        async with s.get('https://api.etherscan.io/api?module=gastracker&action=gasoracle') as r:
            if r.status != 200:
                return await ctx.reply('Failed to fetch gas prices.')
            data = (await r.json()).get('result', {})
    e = discord.Embed(title='⛽ Ethereum Gas Prices', color=0x627eea, timestamp=datetime.now(timezone.utc))
    e.add_field(name='🐢 Slow', value=f'{data.get("SafeGasPrice", "?")} Gwei', inline=True)
    e.add_field(name='🚗 Standard', value=f'{data.get("ProposeGasPrice", "?")} Gwei', inline=True)
    e.add_field(name='🚀 Fast', value=f'{data.get("FastGasPrice", "?")} Gwei', inline=True)
    await ctx.reply(embed=e)

async def setup(bot):
    from discord.ext import commands
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    @commands.guild_only()
    async def _command(ctx, input: str = None):
        await execute(ctx, *input.split() if input else [])
