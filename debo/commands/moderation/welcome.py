import discord
import json
import os

DATA_FILE = './json/welcome-data.json'

name = 'welcome'
aliases = ['goodbye', 'bye']
description = 'Configure welcome and goodbye messages'

def load():
    return json.load(open(DATA_FILE)) if os.path.exists(DATA_FILE) else {}

def save(d):
    with open(DATA_FILE, 'w') as f:
        json.dump(d, f, indent=2)

def default_guild():
    return {
        'welcome': {'enabled': False, 'channelId': None, 'text': None, 'title': None, 'buttons': []},
        'goodbye': {'enabled': False, 'channelId': None, 'text': None, 'title': None, 'buttons': []}
    }

PLACEHOLDERS = '`{user}`: member mention\n`{membercount}`: server member count'

async def execute(ctx, *, args: str = ''):
    if not ctx.author.guild_permissions.manage_guild:
        return await ctx.reply('You need **Manage Server** permission.')

    parts = args.split()
    sub = parts[0].lower() if parts else None
    gid = str(ctx.guild.id)
    data = load()
    data.setdefault(gid, default_guild())
    g = data[gid]


    invoked = ctx.invoked_with.lower()
    kind = 'goodbye' if invoked in ('goodbye', 'bye') else 'welcome'
    cfg = g[kind]


    if sub == 'enable':
        cfg['enabled'] = True
        save(data)
        embed = discord.Embed(color=0xfdbbf5, description=f'**{kind.capitalize()}** messages enabled.')
        return await ctx.reply(embed=embed)


    if sub == 'disable':
        cfg['enabled'] = False
        save(data)
        embed = discord.Embed(color=0xfdbbf5, description=f'**{kind.capitalize()}** messages disabled.')
        return await ctx.reply(embed=embed)


    if sub == 'channel':
        channel = ctx.message.channel_mentions[0] if ctx.message.channel_mentions else None
        if not channel:
            return await ctx.reply('Please mention a channel. e.g. `;welcome channel #general`')
        cfg['channelId'] = str(channel.id)
        save(data)
        embed = discord.Embed(color=0xfdbbf5, description=f'**{kind.capitalize()}** channel set to {channel.mention}.')
        return await ctx.reply(embed=embed)


    if sub in ('text', 'message'):
        
        _, _, text = args.partition(' ')
        text = text.strip() or None
        if not text:
            return await ctx.reply(f'Usage: `;{kind} message <message>` (or `;{kind} text <message>`)\n**Placeholders:**\n{PLACEHOLDERS}')
        cfg['text'] = text
        save(data)
        embed = discord.Embed(color=0xfdbbf5, description=f'**{kind.capitalize()}** text updated.\n\n> {text}')
        return await ctx.reply(embed=embed)


    if sub == 'title':
        title = ' '.join(parts[1:]) if len(parts) > 1 else None
        if not title:
            return await ctx.reply(f'Usage: `;{kind} title <title text>`')
        cfg['title'] = title
        save(data)
        embed = discord.Embed(color=0xfdbbf5, description=f'**{kind.capitalize()}** title set to: **{title}**')
        return await ctx.reply(embed=embed)


    if sub == 'button':
        action = parts[1].lower() if len(parts) > 1 else None
        if action == 'add':
            if len(parts) < 4:
                return await ctx.reply('Usage: `;welcome button add <label> <url>`')
            label = parts[2]
            url = parts[3]
            if not url.startswith('http'):
                return await ctx.reply('URL must start with `http://` or `https://`')
            cfg.setdefault('buttons', []).append({'label': label, 'url': url})
            save(data)
            embed = discord.Embed(color=0xfdbbf5, description=f'Button **{label}** added.')
            return await ctx.reply(embed=embed)
        if action == 'clear':
            cfg['buttons'] = []
            save(data)
            embed = discord.Embed(color=0xfdbbf5, description='All buttons cleared.')
            return await ctx.reply(embed=embed)
        return await ctx.reply('Usage: `;welcome button add <label> <url>` or `;welcome button clear`')


    if sub == 'reset':
        g[kind] = default_guild()[kind]
        save(data)
        embed = discord.Embed(color=0xfdbbf5, description=f'**{kind.capitalize()}** config reset.')
        return await ctx.reply(embed=embed)


    if sub == 'test':
        channel_id = cfg.get('channelId')
        channel = ctx.guild.get_channel(int(channel_id)) if channel_id else ctx.channel
        member = ctx.author
        text = cfg.get('text') or (
            f'Welcome {member.mention} to **{ctx.guild.name}**!'
            if kind == 'welcome' else
            f'**{member}** has left the server.'
        )
        text = text.replace('{user}', member.mention).replace('{membercount}', str(ctx.guild.member_count))
        title = cfg.get('title') or ('Welcome!' if kind == 'welcome' else 'Goodbye!')
        embed = discord.Embed(description=text, color=0xfdbbf5 if kind == 'welcome' else 0xff4444)
        embed.set_author(name=title)
        embed.set_thumbnail(url=member.display_avatar.url)
        view = discord.ui.View()
        buttons = cfg.get('buttons') or []
        for btn in buttons:
            if btn.get('label') and btn.get('url'):
                view.add_item(discord.ui.Button(label=btn['label'], url=btn['url']))
        await channel.send(embed=embed, view=view if buttons else discord.utils.MISSING)
        if channel != ctx.channel:
            await ctx.reply(f'Test {kind} message sent to {channel.mention}.')
        return


    if sub == 'view' or sub is None:
        channel_id = cfg.get('channelId')
        ch = ctx.guild.get_channel(int(channel_id)) if channel_id else None
        status = 'Enabled' if cfg.get('enabled') else 'Disabled'
        embed = discord.Embed(title=f'{kind.capitalize()} Config', color=0xfdbbf5)
        embed.add_field(name='Status', value=status, inline=True)
        embed.add_field(name='Channel', value=ch.mention if ch else 'Not set', inline=True)
        embed.add_field(name='Title', value=cfg.get('title') or 'Default', inline=True)
        embed.add_field(name='Text', value=cfg.get('text') or 'Default', inline=False)
        btns = cfg.get('buttons') or []
        embed.add_field(name='Buttons', value='\n'.join(f'[{b["label"]}]({b["url"]})' for b in btns) or 'None', inline=False)
        embed.add_field(
            name='Commands',
            value=(
                f'`;{kind} enable` / `;{kind} disable`\n'
                f'`;{kind} channel #channel`\n'
                f'`;{kind} message <message>` / `;{kind} text <message>`\n'
                f'`;{kind} title <title>`\n'
                f'`;{kind} button add <label> <url>`\n'
                f'`;{kind} button clear`\n'
                f'`;{kind} test`: preview the message\n'
                f'`;{kind} reset`: reset all settings\n\n'
                f'**Placeholders:** {PLACEHOLDERS}'
            ),
            inline=False
        )
        return await ctx.reply(embed=embed)
