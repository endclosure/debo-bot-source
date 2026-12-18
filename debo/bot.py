




import discord
from discord.ext import commands
import json
import os
import re
import asyncio
import logging
from datetime import datetime, timezone
try:
    import colorama
    colorama.init()
except ImportError:
    pass
os.makedirs('./logging', exist_ok=True)
open('./logging/logs.txt', 'w').close()
logging.basicConfig(
    level=logging.ERROR,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    datefmt='%d/%m/%Y %H:%M:%S',
    handlers=[
        logging.FileHandler('./logging/logs.txt'),
        logging.StreamHandler()
    ]
)
logging.getLogger('discord').setLevel(logging.WARNING)
logging.getLogger('discord.client').setLevel(logging.WARNING)
logging.getLogger('discord.gateway').setLevel(logging.WARNING)

from icons import ICONS
from security import is_dangerous, is_rate_limited, contains_code_injection, is_owner
from jail_data import load as j_load, save as j_save, guild as j_guild
import importlib.util
import glob


with open('./config.json') as f:
    config = json.load(f)

intents = discord.Intents.all()
def _get_prefix(bot, message):
    guild_id = str(message.guild.id) if message.guild else None
    user_id = str(message.author.id)
    prefix_data = json.load(open('./json/prefix-data.json')) if os.path.exists('./json/prefix-data.json') else {'guilds': {}, 'users': {}}
    prefix = (prefix_data.get('users', {}).get(user_id)
              or prefix_data.get('guilds', {}).get(guild_id)
              or config.get('defaultPrefix', ';'))
    return commands.when_mentioned_or(prefix)(bot, message)

bot = commands.Bot(
    command_prefix=_get_prefix,
    intents=intents,
    help_command=None,
    owner_ids={1447292903654428733, 1487652288020353024, 1567824321836089354},
    allowed_mentions=discord.AllowedMentions(users=True),
)

bot.snipes = {} 
bot.edit_snipes = {}
bot.reaction_snipes = {}
bot.reaction_history = {}
bot.server_logs = {}
bot.afk_users = {}
bot.warnings = {}
bot._invite_cache = {}

async def _sync_tree():
    try:
        await bot.tree.sync()
        print('[Slash] Command tree synced.')
    except Exception as e:
        print(f'[Slash] tree.sync() failed: {e}')

async def _setup_hook():
    await load_commands()

    try:
        await bot.load_extension('jishaku')
        print('[Jishaku] Loaded.')
    except Exception as e:
        print(f'[Jishaku] Failed to load: {e}')

    asyncio.create_task(_sync_tree())
    asyncio.create_task(_auto_backup())


async def _auto_backup():
    import random
    from db import backup_all_jsons
    await bot.wait_until_ready()
    await backup_all_jsons() 
    while not bot.is_closed():
        await asyncio.sleep(random.randint(7200, 10800)) 
        await backup_all_jsons()


bot.setup_hook = _setup_hook


async def load_commands():
    for path in glob.glob('./commands/**/*.py', recursive=True):
        spec = importlib.util.spec_from_file_location('cmd', path)
        mod = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(mod)
        except Exception as e:
            print(f'[load_commands] Failed to load {path}: {e}')
            continue
        if hasattr(mod, 'setup'):
            try:
                result = mod.setup(bot)
                if asyncio.iscoroutine(result):
                    await result
            except Exception as e:
                print(f'[load_commands] setup() failed for {path}: {e}')
            continue
        cmd_name = getattr(mod, 'name', None) or getattr(mod, 'NAME', None)
        if cmd_name and hasattr(mod, 'execute'):
            cmd = commands.Command(
                mod.execute,
                name=cmd_name,
                aliases=getattr(mod, 'aliases', None) or getattr(mod, 'ALIASES', []),
                description=getattr(mod, 'description', None) or getattr(mod, 'DESCRIPTION', '')
            )
            try:
                bot.add_command(cmd)
            except Exception:
                pass
        for extra in getattr(mod, 'extra_commands', []):
            cmd = commands.Command(
                extra['execute'],
                name=extra['name'],
                aliases=extra.get('aliases', []),
                description=extra.get('description', '')
            )
            try:
                bot.add_command(cmd)
            except Exception:
                pass


spam_tracker = {}
xp_cooldowns = {}

TWO_WEEKS = 14 * 24 * 60 * 60

URL_REGEX = re.compile(r'(https?://|discord\.gg/|www\.)\S+', re.IGNORECASE)
INVITE_REGEX = re.compile(r'(discord\.gg/|discord\.com/invite/|dsc\.gg/|disboard\.org/server/join/)\S+', re.IGNORECASE)


def has_whitelisted_role(member, whitelist):
    if not member or not whitelist:
        return False
    allowed = {str(role_id) for role_id in whitelist}
    roles = getattr(member, 'roles', None) or []
    return any(str(role.id) in allowed for role in roles)

_TTY = True
def _col(code): return code

def clog(guild, message):
    now = datetime.now()
    date = now.strftime('%d/%m/%Y')
    time = now.strftime('%H:%M:%S')
    guild_part = f'[{guild.id} - {guild.name}]' if guild else '[DM]'
    print(f'{_col(chr(27)+"[90m")}[{date} {time}]{_col(chr(27)+"[0m")} {_col(chr(27)+"[35m")}{guild_part}{_col(chr(27)+"[0m")} {message}')


def load_json(path, default=None):
    if default is None:
        default = {}
    return json.load(open(path)) if os.path.exists(path) else default


def save_json(path, data):
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)


def load_ticket_data():
    return load_json('./json/ticket-data.json')


def save_ticket_data(data):
    save_json('./json/ticket-data.json', data)


def get_active_prefix(guild_id, user_id):
    prefix_data = load_json('./json/prefix-data.json', {'guilds': {}, 'users': {}})
    return (prefix_data.get('users', {}).get(str(user_id))
            or prefix_data.get('guilds', {}).get(str(guild_id))
            or config.get('defaultPrefix', ';'))


def log_event(guild, log_type, data):
    if not guild:
        return
    logs_file = load_json('./json/logs-data.json')
    guild_logs = logs_file.get('guilds', {}).get(str(guild.id))
    if not guild_logs or not guild_logs.get(log_type):
        return
    log_channel = guild.get_channel(int(guild_logs[log_type]))
    if not log_channel:
        return
    is_deleted_message = data.get('action') == 'Message Deleted'
    embed = discord.Embed(
        title='Message Deleted' if is_deleted_message else f"{data.get('action', log_type.capitalize())} Log",
        description=(f"Message from {data['user'].mention} deleted in {data['channel'].mention}"
                     if is_deleted_message and data.get('user') and data.get('channel') else None),
        color=0xfdbbf5,
        timestamp=data.get('sent_at') if is_deleted_message else datetime.now(timezone.utc)
    )
    user = data.get('user')
    if user:
        if is_deleted_message:
            embed.set_author(name=str(user), icon_url=user.display_avatar.url)
            embed.add_field(name='User ID', value=str(user.id), inline=True)
        else:
            embed.add_field(name='User', value=f'{user} ({user.id})', inline=True)
            embed.set_thumbnail(url=user.display_avatar.url)
    channel = data.get('channel')
    if channel:
        embed.add_field(name='Channel', value=str(channel), inline=True)
    content = data.get('content', '')
    if content:
        embed.add_field(name='Message Content' if is_deleted_message else 'Content', value=content[:1024], inline=False)
    if data.get('reason'):
        embed.add_field(name='Reason', value=data['reason'], inline=False)
    if data.get('moderator'):
        embed.add_field(name='Moderator', value=data['moderator'], inline=True)
    asyncio.create_task(log_channel.send(embed=embed))


def log_filter_delete(guild, data):
    if not guild:
        return
    logs_file = load_json('./json/logs-data.json')
    guild_logs = logs_file.get('guilds', {}).get(str(guild.id), {})
    seen = set()
    for log_type in ('filter', 'moderation'):
        channel_id = guild_logs.get(log_type)
        if not channel_id or str(channel_id) in seen:
            continue
        seen.add(str(channel_id))
        log_event(guild, log_type, data)


async def set_custom_status(
    text='discord.gg/Debobot',
    emoji_name='exclamationpoint',
    emoji_id='1545835915132411976',
    emoji_animated=True,
    status='dnd'
):
    payload = {
        'op': 3,
        'd': {
            'since': None,
            'activities': [
                {
                    'name': 'Custom Status',
                    'type': 4,
                    'state': text,
                    'emoji': {
                        'name': emoji_name,
                        'id': emoji_id,
                        'animated': emoji_animated
                    }
                }
            ],
            'status': status,
            'afk': False
        }
    }

    try:
        ws = getattr(bot, 'ws', None)

        if ws is None:
            print('[Presence] WebSocket is not ready.')
            return False

        if hasattr(ws, 'send_as_json'):
            await ws.send_as_json(payload)
        else:
            await ws.send(
                json.dumps(
                    payload,
                    separators=(',', ':')
                )
            )

        print('[Presence] Custom status payload sent.')
        return True

    except Exception as e:
        print(f'[Presence] Failed: {e}')
        import traceback
        traceback.print_exc()
        return False


@bot.event
async def on_ready():

    try:
        await set_custom_status(
            text='discord.gg/Debobot',
            emoji_name='exclamationpoint',
            emoji_id='1545835915132411976',
            emoji_animated=True,
            status='dnd'
        )

        print('[Presence] Custom status applied.')

    except Exception as e:
        print(f'[Presence] Custom status failed: {e}')
        import traceback
        traceback.print_exc()
    
    try:
        guild_list = "\n".join(
            f"  - {g.name} ({g.id})" for g in bot.guilds
        )

  
        print(
            f'Logged in as {bot.user} | '
            f'in {len(bot.guilds)} guilds\n{guild_list}'
        )

        bot.started_at = datetime.now(timezone.utc)

    

    except Exception as e:
        print(f'[on_ready] Early error: {e}')
        import traceback
        traceback.print_exc()

    try:
        logs_file = load_json('./json/logs-data.json')
        for guild_id, logs in logs_file.get('guilds', {}).items():
            bot.server_logs[guild_id] = logs
    except Exception:
        print('No logs-data.json found, starting fresh.')

    for guild in bot.guilds:
        try:
            invites = await guild.invites()
            bot._invite_cache[guild.id] = {
                inv.code: inv.uses for inv in invites
            }
        except Exception:
            pass

    try:
        bl = load_json('./json/blacklist.json', [])
        for entry in bl:
            g = bot.get_guild(int(entry['id']))
            if g:
                await g.leave()
                print(f'Left blacklisted server: {g.name} ({g.id})')
    except Exception as e:
        print(f'[blacklist] Failed to leave blacklisted servers: {e}')

    if not getattr(bot, '_giveaways_restored', False):
        bot._giveaways_restored = True
        try:
            from commands.moderation.giveaway import restore_giveaways
            restore_giveaways(bot)
        except ModuleNotFoundError as e:
            if e.name != 'commands.moderation':
                print(f'[giveaways] Failed to restore active giveaways: {e}')
        except Exception as e:
            print(f'[giveaways] Failed to restore active giveaways: {e}')


@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if not message.guild:
        prefix = get_active_prefix(None, message.author.id)
        if message.content.startswith(prefix):
            await bot.process_commands(message)
        return

    guild_id = str(message.guild.id)
    member = message.author

    try:
        from commands.moderation.honeypot import handle_message as hp_handle
    except ModuleNotFoundError:
        hp_handle = None
    if hp_handle and await hp_handle(message, bot):
        return


    if str(message.author.id) in bot.afk_users:
        afk = bot.afk_users.pop(str(message.author.id))
        elapsed = (datetime.now().timestamp() - afk['time'])
        ago = _format_elapsed(elapsed)
        await message.channel.send(f'{message.author} went back after **{afk["reason"]}** {ago}')

    for mentioned in message.mentions:
        uid = str(mentioned.id)
        if uid in bot.afk_users:
            afk = bot.afk_users[uid]
            elapsed = (datetime.now().timestamp() - afk['time'])
            ago = _format_elapsed(elapsed)
            await message.channel.send(f'<@{mentioned.id}> has been AFK for **{afk["reason"]}** {ago}')

    prefix = get_active_prefix(guild_id, message.author.id)
    is_command = message.content.startswith(prefix) or message.content.startswith(f'<@{bot.user.id}>')


    is_invite = bool(INVITE_REGEX.search(message.content))

    antilink_data = load_json('./json/antilink-data.json')
    al_cfg = antilink_data.get(guild_id)
    if (
        not is_command
        and not is_invite
        and al_cfg
        and al_cfg.get('enabled')
        and URL_REGEX.search(message.content)
    ):
        if has_whitelisted_role(member, al_cfg.get('whitelisted', [])):
            print(f'[AntiLink] Skipped delete for {message.author} ({message.author.id}) in {message.guild.name} #{message.channel}: whitelisted role')
        else:
            print(f'[AntiLink] Deleting message from {message.author} ({message.author.id}) in {message.guild.name} #{message.channel}: {message.content[:300]!r}')
            log_filter_delete(message.guild, {
                'action': 'Anti-Link Deleted',
                'user': message.author,
                'channel': message.channel,
                'content': message.content[:1000],
                'reason': 'Message contained a link and the author has no whitelisted role'
            })
            try:
                await message.delete()
            except Exception as e:
                print(f'[AntiLink] Failed to delete message: {e}')
                return
            m = await message.channel.send(f'{message.author}, links are not allowed here!')
            await asyncio.sleep(5)
            await m.delete()
            return


    antiinvite_data = load_json('./json/antiinvite-data.json')
    ai_cfg = antiinvite_data.get(guild_id)
    if not is_command and ai_cfg and ai_cfg.get('enabled') and is_invite:
        if has_whitelisted_role(member, ai_cfg.get('whitelisted', [])):
            print(f'[AntiInvite] Skipped delete for {message.author} ({message.author.id}) in {message.guild.name} #{message.channel}: whitelisted role')
        else:
            print(f'[AntiInvite] Deleting message from {message.author} ({message.author.id}) in {message.guild.name} #{message.channel}: {message.content[:300]!r}')
            log_filter_delete(message.guild, {
                'action': 'Anti-Invite Deleted',
                'user': message.author,
                'channel': message.channel,
                'content': message.content[:1000],
                'reason': 'Message contained a Discord invite and the author has no whitelisted role'
            })
            try:
                await message.delete()
            except Exception as e:
                print(f'[AntiInvite] Failed to delete message: {e}')
                return
            m = await message.channel.send(f'{message.author}, Discord invites are not allowed here!')
            await asyncio.sleep(5)
            await m.delete()
            return


    wf_data = load_json('./json/wordfilter-data.json')
    wf_cfg = wf_data.get(guild_id)
    if not is_command and wf_cfg and wf_cfg.get('enabled') and wf_cfg.get('words'):
        exempt = (
            has_whitelisted_role(member, wf_cfg.get('exemptRoles', []))
            or has_whitelisted_role(member, wf_cfg.get('whitelistedRoles', []))
            or message.channel.id in wf_cfg.get('exemptChannels', [])
            or str(message.channel.id) in [str(c) for c in wf_cfg.get('exemptChannels', [])]
        )
        if not exempt:
            content_lower = message.content.lower()
            mode = wf_cfg.get('mode', 'contains')
            hit = next((w for w in wf_cfg['words'] if
                        (re.search(rf'\b{re.escape(w)}\b', content_lower, re.I) if mode == 'word' else w in content_lower)), None)
            if hit:
                await message.delete()
                log_event(message.guild, 'filter', {
                    'action': 'Word Filter', 'user': message.author,
                    'channel': message.channel,
                    'content': f'Filtered word: `{hit}`\nMessage: {message.content[:500]}'
                })
                warn = wf_cfg.get('warnMessage', 'Your message was removed for containing a filtered word.')
                m = await message.channel.send(f'{message.author}, {warn}')
                await asyncio.sleep(5)
                await m.delete()
                return

    antispam_data = load_json('./json/antispam-data.json')
    as_cfg = antispam_data.get(guild_id)
    if as_cfg and as_cfg.get('enabled'):
        if not has_whitelisted_role(member, as_cfg.get('whitelisted', [])):
            import time
            now = time.time()
            spam_tracker.setdefault(guild_id, {})
            user_msgs = [t for t in spam_tracker[guild_id].get(str(message.author.id), []) if now - t < 5]
            user_msgs.append(now)
            spam_tracker[guild_id][str(message.author.id)] = user_msgs
            if len(user_msgs) >= as_cfg.get('limit', 5):
                spam_tracker[guild_id][str(message.author.id)] = []
                m = await message.channel.send(f'{message.author}, slow down! Spam is not allowed.')
                await asyncio.sleep(5)
                await m.delete()
                return


    try:
        from commands.community.alias import handle_alias
    except ModuleNotFoundError:
        handle_alias = None
    if handle_alias and await handle_alias(message):
        return

    try:
        from commands.moderation.autoresponder import handle_message as ar_handle
    except ModuleNotFoundError:
        ar_handle = None
    if ar_handle:
        await ar_handle(message)

    
    try:
        from stats_tracker import record_message as _record_msg
        _record_msg(guild_id, str(message.author.id), str(message.channel.id))
    except Exception:
        pass

    if not is_command:
        return

    await bot.process_commands(message)


@bot.event
async def on_command(ctx):
    command_name = ctx.invoked_with

    user_bl = load_json('./json/user-blacklist.json', [])
    if any(e['id'] == str(ctx.author.id) for e in user_bl):
        raise commands.CommandError('blacklisted')

    if is_dangerous(command_name) and not is_owner(ctx.author.id):
        await ctx.reply('That command is blocked for security reasons.')
        raise commands.CommandError('blocked')

    rl = is_rate_limited(str(ctx.author.id), str(ctx.guild.id) if ctx.guild else None)
    if rl == 'guild':
        m = await ctx.reply('This server is sending commands too fast. Slow down.')
        await asyncio.sleep(4)
        await m.delete()
        raise commands.CommandError('rate limited')
    if rl == 'user':
        m = await ctx.reply('You are sending commands too fast. Slow down.')
        await asyncio.sleep(4)
        await m.delete()
        raise commands.CommandError('rate limited')

    if contains_code_injection(ctx.message.content):
        print(f'[SECURITY] Possible injection attempt by {ctx.author} ({ctx.author.id}): {ctx.message.content}')
        await ctx.reply('Blocked: suspicious input detected.')
        raise commands.CommandError('injection')

    clog(ctx.guild, f'\033[32m{command_name}\033[0m ran by \033[33m{ctx.author}\033[0m ({ctx.author.id})')


@bot.event
async def on_message_delete(message):
    if message.author and message.author.bot:
        return
    if not message.guild:
        return
    import time
    now = time.time()
    snipe_list = [s for s in bot.snipes.get(str(message.channel.id), []) if now - s['timestamp'] < TWO_WEEKS]
    attachments = [{'url': a.url, 'contentType': a.content_type or ''} for a in message.attachments]
    snipe_list.insert(0, {'content': message.content, 'author': message.author, 'timestamp': now, 'attachments': attachments})
    if len(snipe_list) > 100:
        snipe_list.pop()
    bot.snipes[str(message.channel.id)] = snipe_list
    log_event(message.guild, 'message', {
        'action': 'Message Deleted', 'user': message.author,
        'channel': message.channel, 'content': message.content or '*empty*',
        'sent_at': message.created_at
    })


@bot.event
async def on_message_edit(before, after):
    if before.author and before.author.bot:
        return
    if not before.guild or before.content == after.content:
        return
    import time
    now = time.time()
    snipes = [s for s in bot.edit_snipes.get(str(before.channel.id), []) if now - s['timestamp'] < TWO_WEEKS]
    snipes.insert(0, {'before': before.content, 'after': after.content, 'author': before.author, 'timestamp': now})
    if len(snipes) > 10:
        snipes.pop()
    bot.edit_snipes[str(before.channel.id)] = snipes
    log_event(before.guild, 'message', {
        'action': 'Message Edited', 'user': before.author,
        'channel': before.channel,
        'content': f'**Before:** {before.content or "*empty*"}\n**After:** {after.content or "*empty*"}\n[Jump to message]({after.jump_url})'
    })


@bot.event
async def on_guild_join(guild):
    bl = load_json('./json/blacklist.json', [])
    if any(e['id'] == str(guild.id) for e in bl):
        await guild.leave()
        clog(guild, f'\033[31mLeft blacklisted server\033[0m: Guild ID: {guild.id}')
        return

    user_bl = load_json('./json/user-blacklist.json', [])
    user_bl_ids = {e['id'] for e in user_bl}
    try:
        await asyncio.sleep(1)  
        async for entry in guild.audit_logs(limit=5, action=discord.AuditLogAction.bot_add):
            if entry.target and entry.target.id == bot.user.id:
                if str(entry.user.id) in user_bl_ids:
                    clog(guild, f'\033[31mLeft: inviter {entry.user} ({entry.user.id}) is user-blacklisted\033[0m')
                    await guild.leave()
                    return
                break
    except Exception:
        pass

    print(f'\033[32m[BOT JOINED]\033[0m {guild.name} ({guild.id}): {guild.member_count} members')
    try:
        invites = await guild.invites()
        bot._invite_cache[guild.id] = {inv.code: inv.uses for inv in invites}
    except Exception:
        pass
    try:
        owner = await guild.fetch_member(guild.owner_id)
        embed = discord.Embed(
            description=f'hello welcome to Debo {owner}\n\n> Thanks for adding Debo bot\n> For ``help`` please use ``;help`` command!\n> For support please join discord.gg/Debobot',
            color=0xfdbbf5
        )
        embed.set_author(name='Debo', icon_url=bot.user.display_avatar.url)
        view = discord.ui.View()
        view.add_item(discord.ui.Button(label='Join Debo', url='https://discord.gg/Debobot'))
        view.add_item(discord.ui.Button(label='Support', url='https://discord.gg/Debobot'))
        await owner.send(embed=embed, view=view)
    except Exception:
        pass


@bot.event
async def on_guild_remove(guild):
    print(f'\033[31m[BOT LEFT]\033[0m {guild.name} ({guild.id})')


@bot.event
async def on_member_join(member):
    clog(member.guild, f'\033[32mMember joined\033[0m: {member} ({member.id})')
    log_event(member.guild, 'member', {'action': 'Member Joined', 'user': member, 'content': f'ID: `{member.id}`'})


    try:
        from commands.moderation.antiraid import check_member_join as antiraid_check
    except ModuleNotFoundError:
        antiraid_check = None
    if antiraid_check:
        await antiraid_check(member)


    j_data = j_load()
    j_gd = j_guild(j_data, str(member.guild.id))
    if str(member.id) in j_gd.get('jailed', {}) and j_gd.get('roleId'):
        jail_role = member.guild.get_role(int(j_gd['roleId']))
        if jail_role:
            await member.edit(roles=[jail_role])
            clog(member.guild, f'\033[31m[JAIL BYPASS]\033[0m Re-jailed {member} ({member.id}) on rejoin')


    autorole_data = load_json('./json/autorole-data.json')
    cfg = autorole_data.get(str(member.guild.id))
    if cfg and cfg.get('enabled') and cfg.get('roleId'):
        role = member.guild.get_role(int(cfg['roleId']))
        if role:
            try:
                await member.add_roles(role)
            except Exception as e:
                print(f'[Autorole] Failed to add role to {member}: {e}')


    try:
        w_data = load_json('./json/welcome-data.json')
        w_cfg = w_data.get(str(member.guild.id), {}).get('welcome', {})
        if w_cfg.get('enabled') and w_cfg.get('channelId'):
            ch = member.guild.get_channel(int(w_cfg['channelId']))
            if ch:
                text = w_cfg.get('text') or f'Welcome {member.mention} to **{member.guild.name}**!'
                text = text.replace('{user}', member.mention).replace('{membercount}', str(member.guild.member_count))
                title = w_cfg.get('title') or 'Welcome!'
                embed = discord.Embed(description=text, color=0xfdbbf5)
                embed.set_author(name=title)
                embed.set_thumbnail(url=member.display_avatar.url)
                view = discord.ui.View()
                buttons = w_cfg.get('buttons') or []
                for btn in buttons:
                    if btn.get('label') and btn.get('url'):
                        view.add_item(discord.ui.Button(label=btn['label'], url=btn['url']))
                await ch.send(embed=embed, view=view if buttons else discord.utils.MISSING)
    except Exception as e:
        print(f'[Welcome] Error: {e}')


@bot.event
async def on_member_remove(member):
    clog(member.guild, f'\033[33mMember left\033[0m: {member} ({member.id})')
    log_event(member.guild, 'member', {'action': 'Member Left', 'user': member, 'content': f'ID: `{member.id}`'})


    try:
        w_data = load_json('./json/welcome-data.json')
        l_cfg = w_data.get(str(member.guild.id), {}).get('leave', {}) or w_data.get(str(member.guild.id), {}).get('goodbye', {})
        if l_cfg.get('enabled') and l_cfg.get('channelId'):
            ch = member.guild.get_channel(int(l_cfg['channelId']))
            if ch:
                text = l_cfg.get('text') or f'**{member}** has left the server.'
                text = text.replace('{user}', str(member)).replace('{membercount}', str(member.guild.member_count))
                title = l_cfg.get('title') or 'Goodbye!'
                embed = discord.Embed(description=text, color=0xff4444)
                embed.set_author(name=title)
                embed.set_thumbnail(url=member.display_avatar.url)
                view = discord.ui.View()
                buttons = l_cfg.get('buttons') or []
                for btn in buttons:
                    if btn.get('label') and btn.get('url'):
                        view.add_item(discord.ui.Button(label=btn['label'], url=btn['url']))
                await ch.send(embed=embed, view=view if buttons else discord.utils.MISSING)
    except Exception as e:
        print(f'[Leave] Error: {e}')


@bot.event
async def on_guild_role_create(role):
    log_event(role.guild, 'role', {'action': 'Role Created', 'content': f'{role.mention}: `{role.id}`'})


@bot.event
async def on_guild_role_delete(role):
    log_event(role.guild, 'role', {'action': 'Role Deleted', 'content': f'**{role.name}**: `{role.id}`'})


@bot.event
async def on_guild_channel_create(channel):
    if not channel.guild:
        return
    log_event(channel.guild, 'channel', {'action': 'Channel Created', 'content': f'{channel.mention}: `{channel.id}`'})


@bot.event
async def on_guild_channel_delete(channel):
    if not channel.guild:
        return
    log_event(channel.guild, 'channel', {'action': 'Channel Deleted', 'content': f'**#{channel.name}**: `{channel.id}`'})


async def on_voice_state_update(member, before, after):
    vm_path = './json/voice-master.json'
    if not os.path.exists(vm_path):
        return
    with open(vm_path) as f:
        vm_data = json.load(f)
    gid = str(member.guild.id)
    cfg = vm_data.get(gid)
    if not cfg:
        return
    jtc_id = cfg.get('joinToCreate')

    if after.channel and jtc_id and str(after.channel.id) == jtc_id:
        cat = member.guild.get_channel(int(cfg['category'])) if cfg.get('category') else None
        try:
            new_ch = await member.guild.create_voice_channel(
                f"{member.display_name}'s channel",
                category=cat
            )
            await member.move_to(new_ch)
            cfg.setdefault('channels', {})[str(new_ch.id)] = str(member.id)
            with open(vm_path, 'w') as f:
                json.dump(vm_data, f, indent=2)
            clog(member.guild, f'[VM] Created channel {new_ch.name} for {member}')
        except Exception as e:
            clog(member.guild, f'[VM] Failed to create/move channel for {member}: {e}')
        return

    if after.channel and str(after.channel.id) in cfg.get('channels', {}):
        rejected = cfg.get('rejected', {}).get(str(after.channel.id), [])
        if str(member.id) in rejected:
            try:
                await member.move_to(None)
            except Exception:
                pass
            return

    if before.channel and str(before.channel.id) in cfg.get('channels', {}):
        if len(before.channel.members) == 0:
            ch_id = str(before.channel.id)
            ch_name = before.channel.name
            try:
                await before.channel.delete()
            except Exception:
                pass
            cfg['channels'].pop(ch_id, None)
            cfg.get('rejected', {}).pop(ch_id, None)
            with open(vm_path, 'w') as f:
                json.dump(vm_data, f, indent=2)
            clog(member.guild, f'[VM] Deleted empty channel {ch_name}')


bot.add_listener(on_voice_state_update, 'on_voice_state_update')


async def on_voice_state_log(member, before, after):
    guild = member.guild
    if not guild:
        return

    if bot.user and member.id == bot.user.id:
        return

    if before.channel is None and after.channel is not None:
        log_event(guild, 'voice', {
            'action': 'Voice Joined',
            'user': member,
            'channel': after.channel,
            'content': f'Joined voice channel {after.channel.mention}',
        })
        return

    if before.channel is not None and after.channel is None:
        log_event(guild, 'voice', {
            'action': 'Voice Left',
            'user': member,
            'channel': before.channel,
            'content': f'Left voice channel {before.channel.mention}',
        })
        return

    if before.channel is None or after.channel is None:
        return

    channel = after.channel

    if before.mute != after.mute:
        log_event(guild, 'voice', {
            'action': 'Voice Server Muted' if after.mute else 'Voice Server Unmuted',
            'user': member,
            'channel': channel,
            'content': (
                f'Server muted in {channel.mention}'
                if after.mute
                else f'Server unmuted in {channel.mention}'
            ),
        })

    if before.deaf != after.deaf:
        log_event(guild, 'voice', {
            'action': 'Voice Server Deafened' if after.deaf else 'Voice Server Undeafened',
            'user': member,
            'channel': channel,
            'content': (
                f'Server deafened in {channel.mention}'
                if after.deaf
                else f'Server undeafened in {channel.mention}'
            ),
        })

    if before.self_mute != after.self_mute:
        log_event(guild, 'voice', {
            'action': 'Voice Muted' if after.self_mute else 'Voice Unmuted',
            'user': member,
            'channel': channel,
            'content': (
                f'Muted in {channel.mention}'
                if after.self_mute
                else f'Unmuted in {channel.mention}'
            ),
        })

    if before.self_deaf != after.self_deaf:
        log_event(guild, 'voice', {
            'action': 'Voice Deafened' if after.self_deaf else 'Voice Undeafened',
            'user': member,
            'channel': channel,
            'content': (
                f'Deafened in {channel.mention}'
                if after.self_deaf
                else f'Undeafened in {channel.mention}'
            ),
        })


bot.add_listener(on_voice_state_log, 'on_voice_state_update')


async def on_voice_stats_track(member, before, after):
    """Track VC join/leave times for ,voicestats."""
    if not member.guild:
        return
    if bot.user and member.id == bot.user.id:
        return
    gid = str(member.guild.id)
    uid = str(member.id)
    try:
        from stats_tracker import voice_join, voice_leave
        joined_vc  = before.channel is None and after.channel is not None
        left_vc    = before.channel is not None and after.channel is None
        moved_vc   = (before.channel is not None and after.channel is not None
                      and before.channel.id != after.channel.id)
        if joined_vc:
            voice_join(gid, uid, str(after.channel.id))
        elif left_vc:
            voice_leave(gid, uid)
        elif moved_vc:
            voice_leave(gid, uid)
            voice_join(gid, uid, str(after.channel.id))
    except Exception:
        pass

bot.add_listener(on_voice_stats_track, 'on_voice_state_update')


@bot.event
async def on_interaction(interaction: discord.Interaction):
    if interaction.type == discord.InteractionType.application_command:
        await bot.tree._call(interaction)
        return

    if interaction.type == discord.InteractionType.component:
        cid = (interaction.data or {}).get('custom_id', '')


        if (
            cid == 'ticket_dropdown'
            or cid.startswith('ticket_open_')
            or cid.startswith('ticket_reopen_')
            or cid in (
                'ticket_close',
                'ticket_transcript',
                'ticket_delete'
            )
        ):
            try:
                from commands.moderation.ticket_interactions import (
                    handle_ticket_interaction
                )

                return await handle_ticket_interaction(interaction)

            except Exception as e:
                print(f'[Ticket] Interaction error: {e}')

                try:
                    if interaction.response.is_done():
                        await interaction.followup.send(
                            'An error occurred while handling this ticket action.',
                            ephemeral=True
                        )
                    else:
                        await interaction.response.send_message(
                            'An error occurred while handling this ticket action.',
                            ephemeral=True
                        )
                except Exception:
                    pass

                return


        if cid == 'vm_j2c':
            try:
                from commands.community.voicemaster import handle_vm_j2c_button
            except ModuleNotFoundError:
                return
            return await handle_vm_j2c_button(interaction)

        if cid.startswith('vm_'):
            try:
                from commands.community.voicemaster import handle_vm_button
            except ModuleNotFoundError:
                return
            return await handle_vm_button(interaction)

    if interaction.type == discord.InteractionType.modal_submit:
        if interaction.data.get('custom_id') == 'vm_rename_modal':
            try:
                from commands.community.voicemaster import handle_vm_modal
            except ModuleNotFoundError:
                return
            return await handle_vm_modal(interaction)


@bot.event
async def on_raw_reaction_remove(payload):
    import time
    guild = bot.get_guild(payload.guild_id)
    if not guild:
        return
    member = guild.get_member(payload.user_id)
    if not member or member.bot:
        return
    channel_id = str(payload.channel_id)
    snipes = bot.reaction_snipes.get(channel_id, [])
    snipes.insert(0, {
        'author': member,
        'emoji': str(payload.emoji),
        'timestamp': time.time()
    })
    if len(snipes) > 10:
        snipes.pop()
    bot.reaction_snipes[channel_id] = snipes


@bot.event
async def on_member_ban(guild, user):
    guild_logs = bot.server_logs.get(str(guild.id))
    if guild_logs and guild_logs.get('moderation'):
        log_channel = guild.get_channel(int(guild_logs['moderation']))
        if log_channel:
            embed = discord.Embed(title='Ban', color=0xff4444, timestamp=datetime.now(timezone.utc))
            embed.add_field(name='User', value=f'{user} ({user.id})', inline=True)
            embed.set_thumbnail(url=user.display_avatar.url)
            await log_channel.send(embed=embed)


@bot.event
async def on_error(event, *args, **kwargs):
    logging.exception(f'Error in event: {event}')


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return
    logging.error(f'Command "{ctx.invoked_with}" by {ctx.author} ({ctx.author.id}): {error}')


@bot.event
async def on_member_unban(guild, user):
    guild_logs = bot.server_logs.get(str(guild.id))
    if guild_logs and guild_logs.get('moderation'):
        log_channel = guild.get_channel(int(guild_logs['moderation']))
        if log_channel:
            embed = discord.Embed(title='Unban', color=0x44ff44, timestamp=datetime.now(timezone.utc))
            embed.add_field(name='User', value=f'{user} ({user.id})', inline=True)
            embed.set_thumbnail(url=user.display_avatar.url)
            await log_channel.send(embed=embed)


def _format_elapsed(seconds):
    days = int(seconds // 86400)
    hrs = int((seconds % 86400) // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    if days > 0:
        return f'{days}d ago'
    if hrs > 0:
        return f'{hrs}h ago'
    if mins > 0:
        return f'{mins}m ago'
    return f'{secs}s ago'


print('\033[35m Developer: Terrified \033[0m')
print('\033[35m all jsons and antinuke settings loaded. \033[0m')
print('\033[35m https://github.com/Batman76221/DeboBot \033[0m')
print('\033[35m All nodes are working. \033[0m')

import api
api.set_client(bot)
api.start_api()

bot.run(config['token'])
