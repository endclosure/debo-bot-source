import aiohttp
import discord

name = 'anime'
aliases = ['mal']
description = 'Search AniList for anime information'

QUERY = '''
query ($search: String) {
  Media(search: $search, type: ANIME) {
    title { romaji english native }
    description(asHtml: false)
    episodes
    status
    averageScore
    popularity
    rankings { rank type allTime }
    startDate { year month day }
    endDate { year month day }
    season
    seasonYear
    format
    source
    genres
    studios(isMain: true) { nodes { name } }
    coverImage { extraLarge }
    siteUrl
  }
}
'''


def _date(d):
    if not d or not d.get('year'):
        return 'N/A'
    parts = [d.get('year'), d.get('month'), d.get('day')]
    return '/'.join(str(p) for p in parts if p)


async def execute(ctx, *args):
    if not args:
        return await ctx.reply('Please provide an anime name. Example: `;anime Naruto`')

    query = ' '.join(args)

    async with ctx.typing():
        try:
            async with aiohttp.ClientSession() as s:
                async with s.post(
                    'https://graphql.anilist.co',
                    json={'query': QUERY, 'variables': {'search': query}},
                    headers={'Content-Type': 'application/json', 'Accept': 'application/json'},
                ) as r:
                    data = await r.json()
        except Exception:
            return await ctx.reply('Failed to reach AniList. Try again later.')

    a = data.get('data', {}).get('Media')
    if not a:
        return await ctx.reply(f'No results found for `{query}`.')

    title = a['title'].get('english') or a['title'].get('romaji') or 'Unknown'
    title_native = a['title'].get('native', '')
    synopsis = (a.get('description') or 'No synopsis available.').replace('<br>', '').replace('<i>', '').replace('</i>', '').replace('<b>', '').replace('</b>', '')
    if len(synopsis) > 400:
        synopsis = synopsis[:400].rstrip() + '…'

    score = f"{a['averageScore']}%" if a.get('averageScore') else 'N/A'
    popularity = f"#{a['popularity']:,}" if a.get('popularity') else 'N/A'
    rank = next((f"#{r['rank']}" for r in (a.get('rankings') or []) if r.get('allTime') and r.get('type') == 'RATED'), 'N/A')
    episodes = a.get('episodes') or 'N/A'
    status = (a.get('status') or 'N/A').replace('_', ' ').title()
    fmt = (a.get('format') or 'N/A').replace('_', ' ').title()
    source = (a.get('source') or 'N/A').replace('_', ' ').title()
    aired = f"{_date(a.get('startDate'))} → {_date(a.get('endDate'))}"
    season = f"{(a.get('season') or '').title()} {a.get('seasonYear') or ''}".strip() or 'N/A'
    genres = ', '.join(a.get('genres') or []) or 'N/A'
    studios = ', '.join(n['name'] for n in (a.get('studios', {}).get('nodes') or [])) or 'N/A'
    image = a.get('coverImage', {}).get('extraLarge')
    url = a.get('siteUrl', '')

    embed = discord.Embed(title=title, url=url, description=f'*{title_native}*\n\n{synopsis}', color=0x02a9ff)
    embed.add_field(name='Score', value=score, inline=True)
    embed.add_field(name='Rank', value=rank, inline=True)
    embed.add_field(name='Popularity', value=popularity, inline=True)
    embed.add_field(name='Episodes', value=str(episodes), inline=True)
    embed.add_field(name='Format', value=fmt, inline=True)
    embed.add_field(name='Status', value=status, inline=True)
    embed.add_field(name='Season', value=season, inline=True)
    embed.add_field(name='Source', value=source, inline=True)
    embed.add_field(name='Studios', value=studios, inline=True)
    embed.add_field(name='Aired', value=aired, inline=False)
    embed.add_field(name='Genres', value=genres, inline=False)
    if image:
        embed.set_thumbnail(url=image)
    embed.set_footer(text='AniList', icon_url='https://anilist.co/img/icons/apple-touch-icon.png')

    await ctx.reply(embed=embed)
