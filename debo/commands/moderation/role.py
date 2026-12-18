import discord

name = 'r'
aliases = ['role']
description = 'Give or take a role from a user'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    parts = args.split()
    if not message.author.guild_permissions.manage_roles:
        return await message.reply('You need Manage Roles permission.')

    if parts and parts[0].lower() == 'all':
        role = message.role_mentions[0] if message.role_mentions else (message.guild.get_role(int(parts[1])) if len(parts) > 1 and parts[1].isdigit() else None)
        if not role:
            return await message.reply('Provide a valid role mention or ID.')
        if role >= message.guild.me.top_role:
            return await message.reply('That role is higher than or equal to my highest role.')
        msg = await message.reply(f'Adding {role.mention} to all members, please wait...')
        members = message.guild.members
        success, failed = 0, 0
        for member in members:
            if role in member.roles:
                continue
            try:
                await member.add_roles(role)
                success += 1
            except Exception:
                failed += 1
        return await msg.edit(content=f'Done! Added {role.mention} to **{success}** members.{f" Failed: {failed}." if failed else ""}')

    member = message.mentions[0] if message.mentions else None
    if not member and args:
        try:
            member = await message.guild.fetch_member(int(parts[0]))
        except Exception:
            pass
    if not member:
        return await message.reply('Provide a valid user mention or ID.')

    role_args = parts[1:] if message.mentions else parts[1:]
    role = message.role_mentions[0] if message.role_mentions else None
    if not role and role_args:
        query = ' '.join(role_args).lower()
        role = (message.guild.get_role(int(role_args[0])) if role_args[0].isdigit() else None) or \
               discord.utils.find(lambda r: r.name.lower() == query, message.guild.roles) or \
               discord.utils.find(lambda r: query in r.name.lower(), message.guild.roles)
    if not role:
        return await message.reply('No role found matching that name.')
    if role >= message.guild.me.top_role:
        return await message.reply('That role is higher than or equal to my highest role.')

    if role in member.roles:
        await member.remove_roles(role)
        embed = discord.Embed(description=f'Removed {role.mention} from {member.mention}', color=0xff4d4d)
    else:
        await member.add_roles(role)
        embed = discord.Embed(description=f'Added {role.mention} to {member.mention}', color=0x4dff91)
    await message.reply(embed=embed)
