import discord

name = 'roleinfo'
aliases = ['ri']
description = 'Get info about a role'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.guild:
        return await message.reply('Server only!')
    role = message.role_mentions[0] if message.role_mentions else None
    if not role and args:
        query = ' '.join(parts).lower()
        role = message.guild.get_role(int(parts[0])) if parts[0].isdigit() else discord.utils.find(lambda r: r.name.lower() == query, message.guild.roles)
    if not role:
        return await message.reply('Please mention a role or provide a role name/ID.')
    perms = [p.replace('_', ' ').lower() for p, v in role.permissions if v][:10]
    embed = discord.Embed(title=f'Role: {role.name}', color=role.color if role.color.value else 0xfdbbf5)
    embed.add_field(name='ID', value=str(role.id), inline=True)
    embed.add_field(name='Color', value=str(role.color), inline=True)
    embed.add_field(name='Position', value=str(role.position), inline=True)
    embed.add_field(name='Members', value=str(len(role.members)), inline=True)
    embed.add_field(name='Mentionable', value='Yes' if role.mentionable else 'No', inline=True)
    embed.add_field(name='Hoisted', value='Yes' if role.hoist else 'No', inline=True)
    embed.add_field(name='Created', value=f'<t:{int(role.created_at.timestamp())}:R>', inline=True)
    embed.add_field(name='Managed', value='Yes (bot/integration)' if role.managed else 'No', inline=True)
    embed.add_field(name='Permissions', value=', '.join(perms) if perms else 'None', inline=False)
    await message.reply(embed=embed)
