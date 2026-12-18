import io
import discord
from playwright.async_api import async_playwright

name = 'screenshot'
aliases = ['ss', 'screen']
description = 'Screenshot a website'

BLOCKED = ('localhost', '127.', '0.0.0.0', '192.168.', '10.', '169.254.')


async def execute(ctx, url: str = None):
    if not url:
        return await ctx.reply('Please provide a URL. Example: `;screenshot https://google.com`')

    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url

    if any(b in url for b in BLOCKED):
        return await ctx.reply('That URL is not allowed.')

    async with ctx.typing():
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(args=['--no-sandbox', '--disable-setuid-sandbox'])
                page = await browser.new_page(viewport={'width': 1280, 'height': 720})
                await page.goto(url, wait_until='domcontentloaded', timeout=30000)
                await page.wait_for_timeout(3000)
                img = await page.screenshot(type='png', full_page=False)
                await browser.close()
        except Exception as e:
            return await ctx.reply(f'Failed to screenshot: `{e}`')

    embed = discord.Embed(color=0xfdbbf5)
    embed.set_author(name=url[:100])
    embed.set_image(url='attachment://screenshot.png')
    await ctx.reply(embed=embed, file=discord.File(io.BytesIO(img), filename='screenshot.png'))
