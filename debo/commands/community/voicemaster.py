import discord, json, os
from datetime import datetime, timezone
from discord.ext import commands
from icons import ICONS

NAME = 'voicemaster'
ALIASES = ['vm']
DESCRIPTION = 'Voice Master system commands'

PINK = 0x9932cc
VM_PATH = './json/voice-master.json'
VM_LOG_PATH = './json/voice-master-log.json'


def _load():
    return json.load(open(VM_PATH)) if os.path.exists(VM_PATH) else {}


def _save(d):
    with open(VM_PATH, 'w') as f:
        json.dump(d, f, indent=2)


def _log(guild_id, event, data):
    logs = {}
    if os.path.exists(VM_LOG_PATH):
        try:
            with open(VM_LOG_PATH) as f:
                logs = json.load(f)
        except Exception:
            pass
    logs.setdefault(str(guild_id), []).append({
        'event': event,
        'timestamp': datetime.now(timezone.utc).isoformat(),
        **data
    })
    logs[str(guild_id)] = logs[str(guild_id)][-500:]
    with open(VM_LOG_PATH, 'w') as f:
        json.dump(logs, f, indent=2)


def _embed(title, description=None):
    return discord.Embed(title=title, description=description, color=PINK, timestamp=datetime.now(timezone.utc))


def _interface_embed(bot_user):
    e = discord.Embed(
        title='Voicemaster Menu',
        description=(
            'Welcome to the Voicemaster interface! Here you can manage your voice channels with ease.\n\n'
            f'{ICONS["lock"]} **Lock**: Lock your voice channel\n'
            f'{ICONS["unlock"]} **Unlock**: Unlock your voice channel\n'
            f'{ICONS["ghost"]} **Hide**: Hide your voice channel\n'
            f'{ICONS["unghost"]} **Reveal**: Reveal your hidden voice channel\n'
            f'{ICONS["edit"]} **Rename**: Rename your voice channel\n'
            f'{ICONS["crown"]} **Claim**: Claim an unclaimed voice channel\n'
            f'{ICONS["plus"]} **Increase**: Increase the user limit\n'
            f'{ICONS["minus"]} **Decrease**: Decrease the user limit\n'
            f'{ICONS["trashcan"]} **Delete**: Delete your voice channel\n'
            f'{ICONS["view"]} **Information**: View channel information\n'
            f'{ICONS["plus"]} **J2C**: View the Join to Create channel'
        ),
        color=PINK,
        timestamp=datetime.now(timezone.utc)
    )
    if bot_user:
        e.set_thumbnail(url=bot_user.display_avatar.url)
    return e


def _interface_view():
    view = discord.ui.View(timeout=None)
    view.add_item(discord.ui.Button(custom_id='vm_lock',     label='Lock',        style=discord.ButtonStyle.secondary, emoji=discord.PartialEmoji.from_str(ICONS['lock']),     row=0))
    view.add_item(discord.ui.Button(custom_id='vm_unlock',   label='Unlock',      style=discord.ButtonStyle.secondary, emoji=discord.PartialEmoji.from_str(ICONS['unlock']),   row=0))
    view.add_item(discord.ui.Button(custom_id='vm_hide',     label='Hide',        style=discord.ButtonStyle.secondary, emoji=discord.PartialEmoji.from_str(ICONS['ghost']),    row=0))
    view.add_item(discord.ui.Button(custom_id='vm_unhide',   label='Reveal',      style=discord.ButtonStyle.secondary, emoji=discord.PartialEmoji.from_str(ICONS['unghost']),  row=0))
    view.add_item(discord.ui.Button(custom_id='vm_rename',   label='Rename',      style=discord.ButtonStyle.primary,   emoji=discord.PartialEmoji.from_str(ICONS['edit']),     row=0))
    view.add_item(discord.ui.Button(custom_id='vm_claim',    label='Claim',       style=discord.ButtonStyle.secondary, emoji=discord.PartialEmoji.from_str(ICONS['crown']),    row=1))
    view.add_item(discord.ui.Button(custom_id='vm_increase', label='Increase',    style=discord.ButtonStyle.success,   emoji=discord.PartialEmoji.from_str(ICONS['plus']),     row=1))
    view.add_item(discord.ui.Button(custom_id='vm_decrease', label='Decrease',    style=discord.ButtonStyle.success,   emoji=discord.PartialEmoji.from_str(ICONS['minus']),    row=1))
    view.add_item(discord.ui.Button(custom_id='vm_delete',   label='Delete',      style=discord.ButtonStyle.danger,    emoji=discord.PartialEmoji.from_str(ICONS['trashcan']), row=1))
    view.add_item(discord.ui.Button(custom_id='vm_info',     label='Information', style=discord.ButtonStyle.primary,   emoji=discord.PartialEmoji.from_str(ICONS['view']),     row=1))
    view.add_item(discord.ui.Button(custom_id='vm_j2c',      label='J2C',         style=discord.ButtonStyle.secondary, emoji=discord.PartialEmoji.from_str(ICONS['plus']),     row=2))
    return view


async def handle_vm_button(interaction: discord.Interaction):
    member = interaction.user
    guild = interaction.guild
    action = interaction.custom_id
    data = _load()
    gid = str(guild.id)
    cfg = data.get(gid, {})

    if action == 'vm_rename':
        modal = discord.ui.Modal(title='Rename Voice Channel', custom_id='vm_rename_modal')
        modal.add_item(discord.ui.TextInput(
            custom_id='vm_rename_input',
            label='New channel name',
            style=discord.TextStyle.short,
            required=True
        ))
        return await interaction.response.send_modal(modal)

    await interaction.response.defer(ephemeral=True)

    if not cfg:
        return await interaction.followup.send('VoiceMaster is not set up in this server.', ephemeral=True)

    vc = member.voice.channel if member.voice else None
    if not vc or str(vc.id) not in cfg.get('channels', {}):
        return await interaction.followup.send('You must be in your VoiceMaster channel to use this.', ephemeral=True)

    owner_id = cfg['channels'][str(vc.id)]
    is_owner = str(member.id) == owner_id or member.guild_permissions.administrator

    if not is_owner and action not in ('vm_claim', 'vm_info'):
        return await interaction.followup.send('Only the channel owner can do this.', ephemeral=True)

    try:
        if action == 'vm_lock':
            await vc.set_permissions(guild.default_role, connect=False)
            _log(gid, 'lock', {'channel_id': str(vc.id), 'by': str(member.id)})
            return await interaction.followup.send(f'{ICONS["lock"]} Channel locked.', ephemeral=True)

        if action == 'vm_unlock':
            await vc.set_permissions(guild.default_role, connect=None)
            _log(gid, 'unlock', {'channel_id': str(vc.id), 'by': str(member.id)})
            return await interaction.followup.send(f'{ICONS["unlock"]} Channel unlocked.', ephemeral=True)

        if action == 'vm_hide':
            await vc.set_permissions(guild.default_role, view_channel=False)
            _log(gid, 'hide', {'channel_id': str(vc.id), 'by': str(member.id)})
            return await interaction.followup.send('Channel hidden.', ephemeral=True)

        if action == 'vm_unhide':
            await vc.set_permissions(guild.default_role, view_channel=None)
            _log(gid, 'reveal', {'channel_id': str(vc.id), 'by': str(member.id)})
            return await interaction.followup.send('Channel revealed.', ephemeral=True)

        if action == 'vm_increase':
            new_limit = min((vc.user_limit or 0) + 1, 99)
            await vc.edit(user_limit=new_limit)
            _log(gid, 'limit', {'channel_id': str(vc.id), 'limit': new_limit, 'by': str(member.id)})
            return await interaction.followup.send(f'User limit set to **{new_limit}**.', ephemeral=True)

        if action == 'vm_decrease':
            new_limit = max((vc.user_limit or 1) - 1, 0)
            await vc.edit(user_limit=new_limit)
            _log(gid, 'limit', {'channel_id': str(vc.id), 'limit': new_limit, 'by': str(member.id)})
            return await interaction.followup.send(f'User limit set to **{new_limit or "unlimited"}**.', ephemeral=True)

        if action == 'vm_delete':
            cfg['channels'].pop(str(vc.id), None)
            cfg.setdefault('rejected', {}).pop(str(vc.id), None)
            _save(data)
            _log(gid, 'channel_deleted', {'channel_id': str(vc.id), 'channel_name': vc.name, 'by': str(member.id)})
            await vc.delete()
            return await interaction.followup.send('Channel deleted.', ephemeral=True)

        if action == 'vm_claim':
            owner_in_vc = any(str(m.id) == owner_id for m in vc.members)
            if owner_in_vc:
                return await interaction.followup.send('The owner is still in the channel.', ephemeral=True)
            cfg['channels'][str(vc.id)] = str(member.id)
            _save(data)
            _log(gid, 'claim', {'channel_id': str(vc.id), 'by': str(member.id)})
            return await interaction.followup.send('You claimed this channel.', ephemeral=True)

        if action == 'vm_info':
            try:
                owner = await guild.fetch_member(int(owner_id))
                owner_str = owner.mention
            except Exception:
                owner_str = f'<@{owner_id}>'
            e = discord.Embed(title=vc.name, color=PINK)
            e.add_field(name='Owner', value=owner_str, inline=True)
            e.add_field(name='Members', value=str(len(vc.members)), inline=True)
            e.add_field(name='Limit', value=str(vc.user_limit) if vc.user_limit else 'Unlimited', inline=True)
            return await interaction.followup.send(embed=e, ephemeral=True)

    except Exception as err:
        return await interaction.followup.send(f'Something went wrong: {err}', ephemeral=True)


async def handle_vm_j2c_button(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    guild = interaction.guild
    data = _load()
    cfg = data.get(str(guild.id), {})
    if not cfg:
        return await interaction.followup.send('VoiceMaster is not set up in this server.', ephemeral=True)
    jtc_id = cfg.get('joinToCreate')
    jtc = guild.get_channel(int(jtc_id)) if jtc_id else None
    if jtc:
        return await interaction.followup.send(f'Join to Create channel: {jtc.mention}\nJoin it to get your own voice channel!', ephemeral=True)
    return await interaction.followup.send('No Join to Create channel is configured.', ephemeral=True)


async def handle_vm_modal(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    member = interaction.user
    guild = interaction.guild
    data = _load()
    gid = str(guild.id)
    cfg = data.get(gid, {})

    vc = member.voice.channel if member.voice else None
    if not vc or str(vc.id) not in cfg.get('channels', {}):
        return await interaction.followup.send('You must be in your VoiceMaster channel.', ephemeral=True)

    owner_id = cfg['channels'][str(vc.id)]
    if str(member.id) != owner_id and not member.guild_permissions.administrator:
        return await interaction.followup.send('Only the channel owner can do this.', ephemeral=True)

    new_name = interaction.data['components'][0]['components'][0]['value']
    await vc.edit(name=new_name)
    _log(gid, 'rename', {'channel_id': str(vc.id), 'new_name': new_name, 'by': str(member.id)})
    return await interaction.followup.send(f'Channel renamed to **{new_name}**.', ephemeral=True)


async def execute(ctx, *args):
    sub = args[0].lower() if args else ''
    gid = str(ctx.guild.id)
    data = _load()
    cfg = data.get(gid, {})
    member = ctx.author

    owned_ch = None
    for ch_id, owner_id in cfg.get('channels', {}).items():
        if str(owner_id) == str(member.id):
            owned_ch = ctx.guild.get_channel(int(ch_id))
            break

    if sub == 'setup':
        if not member.guild_permissions.manage_guild:
            return await ctx.reply('You need **Manage Server** to set up VoiceMaster.')
        if cfg:
            jtc_exists = cfg.get('joinToCreate') and ctx.guild.get_channel(int(cfg['joinToCreate']))
            cat_exists = cfg.get('category') and ctx.guild.get_channel(int(cfg['category']))
            if jtc_exists or cat_exists:
                return await ctx.reply('VoiceMaster is already set up. Delete the existing channels first or use `;voicemaster reset`.')
        cat = await ctx.guild.create_category('Voice Channels')
        jtc = await ctx.guild.create_voice_channel('➕ Join to Create', category=cat)
        iface = await ctx.guild.create_text_channel('vm-interface', category=cat)
        data[gid] = {'category': str(cat.id), 'joinToCreate': str(jtc.id), 'interfaceChannel': str(iface.id), 'channels': {}, 'rejected': {}}
        _save(data)
        _log(gid, 'setup', {'by': str(member.id), 'category': str(cat.id), 'jtc': str(jtc.id)})
        e = _embed('VoiceMaster Setup ✅')
        e.add_field(name='Category', value=cat.mention, inline=True)
        e.add_field(name='Join to Create', value=jtc.mention, inline=True)
        e.add_field(name='Interface', value=iface.mention, inline=True)
        await ctx.reply(embed=e)
        await iface.send(embed=_interface_embed(ctx.bot.user), view=_interface_view())
        return

    if sub == 'reset':
        if not member.guild_permissions.manage_guild:
            return await ctx.reply('You need **Manage Server** to reset VoiceMaster.')
        if gid in data:
            del data[gid]
        _save(data)
        _log(gid, 'reset', {'by': str(member.id)})
        return await ctx.reply('VoiceMaster configuration reset.')

    if sub == 'interface':
        if not member.guild_permissions.manage_guild:
            return await ctx.reply('You need **Manage Server** to post the interface.')
        await ctx.channel.send(embed=_interface_embed(ctx.bot.user), view=_interface_view())
        return await ctx.reply('Interface posted.', delete_after=3)

    if not cfg:
        return await ctx.reply('VoiceMaster is not set up. Use `;voicemaster setup`.')

    if sub == 'name':
        if not owned_ch:
            return await ctx.reply("You don't own a voice channel.")
        new_name = ' '.join(args[1:]) if len(args) > 1 else ''
        if not new_name:
            return await ctx.reply('Provide a name.')
        await owned_ch.edit(name=new_name)
        _log(gid, 'rename', {'channel_id': str(owned_ch.id), 'new_name': new_name, 'by': str(member.id)})
        return await ctx.reply(f'Channel renamed to **{new_name}**.')

    if sub == 'limit':
        if not owned_ch:
            return await ctx.reply("You don't own a voice channel.")
        try:
            limit = int(args[1]) if len(args) > 1 else 0
        except ValueError:
            return await ctx.reply('Provide a valid number.')
        await owned_ch.edit(user_limit=limit)
        _log(gid, 'limit', {'channel_id': str(owned_ch.id), 'limit': limit, 'by': str(member.id)})
        return await ctx.reply(f'User limit set to **{limit or "unlimited"}**.')

    if sub == 'lock':
        if not owned_ch:
            return await ctx.reply("You don't own a voice channel.")
        await owned_ch.set_permissions(ctx.guild.default_role, connect=False)
        _log(gid, 'lock', {'channel_id': str(owned_ch.id), 'by': str(member.id)})
        return await ctx.reply(f'{ICONS["lock"]} Channel locked.')

    if sub == 'unlock':
        if not owned_ch:
            return await ctx.reply("You don't own a voice channel.")
        await owned_ch.set_permissions(ctx.guild.default_role, connect=None)
        _log(gid, 'unlock', {'channel_id': str(owned_ch.id), 'by': str(member.id)})
        return await ctx.reply(f'{ICONS["unlock"]} Channel unlocked.')

    if sub == 'hide':
        if not owned_ch:
            return await ctx.reply("You don't own a voice channel.")
        await owned_ch.set_permissions(ctx.guild.default_role, view_channel=False)
        _log(gid, 'hide', {'channel_id': str(owned_ch.id), 'by': str(member.id)})
        return await ctx.reply('Channel hidden.')

    if sub == 'reveal':
        if not owned_ch:
            return await ctx.reply("You don't own a voice channel.")
        await owned_ch.set_permissions(ctx.guild.default_role, view_channel=None)
        _log(gid, 'reveal', {'channel_id': str(owned_ch.id), 'by': str(member.id)})
        return await ctx.reply('Channel revealed.')

    if sub == 'kick':
        if not owned_ch:
            return await ctx.reply("You don't own a voice channel.")
        target = ctx.message.mentions[0] if ctx.message.mentions else None
        if not target:
            return await ctx.reply('Mention a member to kick.')
        if target.voice and target.voice.channel == owned_ch:
            await target.move_to(None)
        _log(gid, 'kick', {'channel_id': str(owned_ch.id), 'target': str(target.id), 'by': str(member.id)})
        return await ctx.reply(f'Kicked {target.mention} from your channel.')

    if sub == 'permit':
        if not owned_ch:
            return await ctx.reply("You don't own a voice channel.")
        target = ctx.message.mentions[0] if ctx.message.mentions else None
        if not target:
            return await ctx.reply('Mention a member to permit.')
        await owned_ch.set_permissions(target, connect=True)
        cfg.setdefault('rejected', {}).get(str(owned_ch.id), [])
        rejected = cfg.setdefault('rejected', {}).get(str(owned_ch.id), [])
        if str(target.id) in rejected:
            rejected.remove(str(target.id))
            _save(data)
        _log(gid, 'permit', {'channel_id': str(owned_ch.id), 'target': str(target.id), 'by': str(member.id)})
        return await ctx.reply(f'Permitted {target.mention} to join.')

    if sub == 'reject':
        if not owned_ch:
            return await ctx.reply("You don't own a voice channel.")
        target = ctx.message.mentions[0] if ctx.message.mentions else None
        if not target:
            return await ctx.reply('Mention a member to reject.')
        await owned_ch.set_permissions(target, connect=False)
        if target.voice and target.voice.channel == owned_ch:
            await target.move_to(None)
        rejected = cfg.setdefault('rejected', {}).setdefault(str(owned_ch.id), [])
        if str(target.id) not in rejected:
            rejected.append(str(target.id))
        _save(data)
        _log(gid, 'reject', {'channel_id': str(owned_ch.id), 'target': str(target.id), 'by': str(member.id)})
        return await ctx.reply(f'Rejected {target.mention} from your channel.')

    if sub == 'claim':
        for ch_id, owner_id in list(cfg.get('channels', {}).items()):
            ch = ctx.guild.get_channel(int(ch_id))
            if not ch:
                continue
            owner_in_vc = any(str(m.id) == owner_id for m in ch.members)
            if not owner_in_vc and member in ch.members:
                cfg['channels'][ch_id] = str(member.id)
                _save(data)
                _log(gid, 'claim', {'channel_id': ch_id, 'by': str(member.id)})
                return await ctx.reply(f'You claimed {ch.mention}.')
        return await ctx.reply('No claimable channel found.')

    if sub == 'transfer':
        if not owned_ch:
            return await ctx.reply("You don't own a voice channel.")
        target = ctx.message.mentions[0] if ctx.message.mentions else None
        if not target:
            return await ctx.reply('Mention a member to transfer to.')
        for ch_id, owner_id in cfg.get('channels', {}).items():
            if str(owner_id) == str(member.id):
                cfg['channels'][ch_id] = str(target.id)
                _save(data)
                _log(gid, 'transfer', {'channel_id': ch_id, 'from': str(member.id), 'to': str(target.id)})
                return await ctx.reply(f'Transferred ownership to {target.mention}.')
        return await ctx.reply("You don't own a channel.")

    if sub == 'log':
        if not member.guild_permissions.manage_guild:
            return await ctx.reply('You need **Manage Server** to view logs.')
        logs = {}
        if os.path.exists(VM_LOG_PATH):
            with open(VM_LOG_PATH) as f:
                logs = json.load(f)
        entries = logs.get(gid, [])[-10:]
        if not entries:
            return await ctx.reply('No VoiceMaster logs for this server.')
        lines = [f'`{e["timestamp"][:19]}` **{e["event"]}**' + (f': ch:`{e.get("channel_id","?")}` by:`{e.get("by","?")}`' if e.get("by") else '') for e in reversed(entries)]
        e = _embed('VoiceMaster Logs (last 10)', '\n'.join(lines))
        return await ctx.reply(embed=e)

    e = _embed('VoiceMaster', '**Subcommands:** setup, reset, interface, name, limit, lock, unlock, hide, reveal, kick, permit, reject, claim, transfer, log')
    return await ctx.reply(embed=e)


def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    @commands.guild_only()
    async def _command(ctx, *, input: str = None):
        await execute(ctx, *input.split() if input else [])
