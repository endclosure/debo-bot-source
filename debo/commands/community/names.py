import asyncio
import json
import os
import re
from datetime import datetime, timezone
import discord
from discord.ext import commands

NAME = 'names'
ALIASES = ['usernamehistory', 'uh', 'namehistory', 'nicknames', 'usernames']
DESCRIPTION = 'View username and nickname history of a member or yourself'


def _get_data_path():
    candidates = [
        os.path.join(os.path.dirname(__file__), '../../json/names-data.json'),
        os.path.join(os.path.dirname(__file__), '../json/names-data.json'),
        './json/names-data.json',
        './purify in python/json/names-data.json',
    ]
    for p in candidates:
        if os.path.exists(p):
            return os.path.abspath(p)
    return os.path.abspath(candidates[0])


def _load_names_data() -> dict:
    path = _get_data_path()
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def _save_names_data(data: dict):
    path = _get_data_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _get_embed_color(guild=None) -> int:
    guild_id = str(guild.id) if guild else None
    ec_candidates = [
        os.path.join(os.path.dirname(__file__), '../../json/embed-color-data.json'),
        os.path.join(os.path.dirname(__file__), '../json/embed-color-data.json'),
        './json/embed-color-data.json',
        './purify in python/json/embed-color-data.json',
    ]
    for p in ec_candidates:
        if os.path.exists(p):
            try:
                with open(p, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                hex_color = data.get(guild_id) or data.get('guilds', {}).get(guild_id)
                if hex_color:
                    return int(hex_color.lstrip('#'), 16)
            except Exception:
                pass
    return 0xfdbbf5


def record_name_change(user_id: int, category: str, name: str):
    if not name or not name.strip():
        return
    data = _load_names_data()
    uid = str(user_id)
    if uid not in data:
        data[uid] = {'usernames': [], 'nicknames': [], 'displayNames': []}
    if category not in data[uid]:
        data[uid][category] = []
    if not data[uid][category] or data[uid][category][-1] != name:
        data[uid][category].append(name)
        _save_names_data(data)


def record_pfp_change(user_id: int):
    data = _load_names_data()
    uid = str(user_id)
    if uid not in data:
        data[uid] = {'usernames': [], 'nicknames': [], 'displayNames': []}
    data[uid]['pfpChanges'] = data[uid].get('pfpChanges', 0) + 1
    _save_names_data(data)


async def _fetch_user_info(ctx, target_id: int, names_data: dict) -> tuple:
    if ctx.guild:
        member = ctx.guild.get_member(target_id)
        if member:
            return member.id, member.display_name, member.display_avatar.url

    user = ctx.bot.get_user(target_id)
    if user:
        return user.id, user.display_name, user.display_avatar.url

    try:
        user = await ctx.bot.fetch_user(target_id)
        if user:
            return user.id, user.display_name, user.display_avatar.url
    except Exception:
        pass

    uid_str = str(target_id)
    u_data = names_data.get(uid_str, {})
    usernames = u_data.get('usernames', [])
    display_names = u_data.get('displayNames', [])
    fallback_name = (
        usernames[-1] if usernames else (
            display_names[-1] if display_names else f"User ({target_id})"
        )
    )
    fallback_avatar = "https://cdn.discordapp.com/embed/avatars/0.png"
    return target_id, fallback_name, fallback_avatar


async def _resolve_target(ctx, user_arg, names_data: dict) -> tuple:
    if not user_arg or not str(user_arg).strip():
        mentions = getattr(ctx.message, 'mentions', []) if getattr(ctx, 'message', None) else []
        if mentions:
            target = mentions[0]
            return target.id, target.display_name, target.display_avatar.url
        target = ctx.author
        return target.id, target.display_name, target.display_avatar.url

    if isinstance(user_arg, (discord.Member, discord.User)):
        return user_arg.id, user_arg.display_name, user_arg.display_avatar.url

    arg_str = str(user_arg).strip()

    mentions = getattr(ctx.message, 'mentions', []) if getattr(ctx, 'message', None) else []
    if mentions:
        target = mentions[0]
        return target.id, target.display_name, target.display_avatar.url

    mention_match = re.search(r'<@!?([0-9]{15,21})>', arg_str)
    if mention_match:
        target_id = int(mention_match.group(1))
        return await _fetch_user_info(ctx, target_id, names_data)

    if re.fullmatch(r'[0-9]{15,21}', arg_str):
        target_id = int(arg_str)
        return await _fetch_user_info(ctx, target_id, names_data)

    q = arg_str.lower()
    if ctx.guild:
        for m in ctx.guild.members:
            if q == m.name.lower() or q == (m.global_name or '').lower() or q == m.display_name.lower():
                return m.id, m.display_name, m.display_avatar.url
            if m.nick and q == m.nick.lower():
                return m.id, m.display_name, m.display_avatar.url

    for u in ctx.bot.users:
        if q == u.name.lower() or q == (u.global_name or '').lower():
            return u.id, u.display_name, u.display_avatar.url

    for uid_str, d in names_data.items():
        if any(q == u.lower() for u in d.get('usernames', [])):
            return await _fetch_user_info(ctx, int(uid_str), names_data)
        if any(q == n.lower() for n in d.get('displayNames', [])):
            return await _fetch_user_info(ctx, int(uid_str), names_data)
        if any(q == k.lower() for k in d.get('nicknames', [])):
            return await _fetch_user_info(ctx, int(uid_str), names_data)

    if ctx.guild:
        for m in ctx.guild.members:
            if q in m.name.lower() or q in (m.global_name or '').lower() or q in m.display_name.lower():
                return m.id, m.display_name, m.display_avatar.url
            if m.nick and q in m.nick.lower():
                return m.id, m.display_name, m.display_avatar.url

    for uid_str, d in names_data.items():
        if any(q in u.lower() for u in d.get('usernames', [])):
            return await _fetch_user_info(ctx, int(uid_str), names_data)
        if any(q in n.lower() for n in d.get('displayNames', [])):
            return await _fetch_user_info(ctx, int(uid_str), names_data)

    return None, None, None


def _build_embed_pages(target_name: str, target_avatar: str, target_id: int, u_data: dict, color: int) -> list:
    usernames = u_data.get('usernames', []) if u_data else []
    display_names = u_data.get('displayNames', []) if u_data else []
    nicknames = u_data.get('nicknames', []) if u_data else []
    pfp_changes = u_data.get('pfpChanges', 0) if u_data else 0

    entries = []
    for name in usernames:
        if name and name.strip():
            entries.append((name.strip(), 'username'))
    for name in display_names:
        if name and name.strip():
            entries.append((name.strip(), 'display name'))
    for name in nicknames:
        if name and name.strip():
            entries.append((name.strip(), 'nickname'))

    total_names = len(entries)

    if not entries:
        embed = discord.Embed(
            description="No past names found for this user.",
            color=color,
            timestamp=datetime.now(timezone.utc)
        )
        embed.set_author(name=f"{target_name}'s Past Names", icon_url=target_avatar)
        footer_parts = ["0 past names"]
        if pfp_changes > 0:
            footer_parts.append(f"{pfp_changes} avatar change{'s' if pfp_changes != 1 else ''}")
        embed.set_footer(text=" • ".join(footer_parts))
        return [embed]

    per_page = 10
    total_pages = (total_names + per_page - 1) // per_page
    embeds = []

    for p in range(total_pages):
        chunk = entries[p * per_page : (p + 1) * per_page]
        lines = []
        for idx, (name, kind) in enumerate(chunk, start=p * per_page + 1):
            safe_name = discord.utils.escape_markdown(name.replace('`', "'"))
            lines.append(f"`{idx:02d}` {safe_name} *({kind})*")

        embed = discord.Embed(
            description="\n".join(lines),
            color=color,
            timestamp=datetime.now(timezone.utc)
        )
        embed.set_author(name=f"{target_name}'s Past Names", icon_url=target_avatar)

        footer_parts = []
        if total_pages > 1:
            footer_parts.append(f"Page {p + 1}/{total_pages}")
        footer_parts.append(f"{total_names} total name{'s' if total_names != 1 else ''}")
        if pfp_changes > 0:
            footer_parts.append(f"{pfp_changes} avatar change{'s' if pfp_changes != 1 else ''}")

        embed.set_footer(text=" • ".join(footer_parts))
        embeds.append(embed)

    return embeds


class NamesPaginator(discord.ui.View):
    def __init__(self, ctx, embeds: list):
        super().__init__(timeout=90.0)
        self.ctx = ctx
        self.embeds = embeds
        self.current_page = 0
        self.message = None
        self._update_buttons()

    def _update_buttons(self):
        self.prev_btn.disabled = (self.current_page == 0)
        self.next_btn.disabled = (self.current_page >= len(self.embeds) - 1)
        self.page_indicator.label = f"{self.current_page + 1}/{len(self.embeds)}"

    @discord.ui.button(label="<", style=discord.ButtonStyle.secondary)
    async def prev_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            return await interaction.response.send_message("You cannot use this menu.", ephemeral=True)
        self.current_page -= 1
        self._update_buttons()
        await interaction.response.edit_message(embed=self.embeds[self.current_page], view=self)

    @discord.ui.button(label="1/1", style=discord.ButtonStyle.secondary, disabled=True)
    async def page_indicator(self, interaction: discord.Interaction, button: discord.ui.Button):
        pass

    @discord.ui.button(label=">", style=discord.ButtonStyle.secondary)
    async def next_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            return await interaction.response.send_message("You cannot use this menu.", ephemeral=True)
        self.current_page += 1
        self._update_buttons()
        await interaction.response.edit_message(embed=self.embeds[self.current_page], view=self)

    async def on_timeout(self):
        for child in self.children:
            child.disabled = True
        try:
            if self.message:
                await self.message.edit(view=self)
        except Exception:
            pass


async def execute(ctx, *args, **kwargs):
    user_arg = kwargs.get('user')
    if user_arg is None:
        if args:
            user_arg = args[0] if len(args) == 1 else ' '.join(str(a) for a in args)
        else:
            user_arg = None

    names_data = _load_names_data()
    color = _get_embed_color(getattr(ctx, 'guild', None))

    target_id, target_name, target_avatar = await _resolve_target(ctx, user_arg, names_data)
    if not target_id:
        embed = discord.Embed(
            description=f"Could not find any user matching `{user_arg}`.",
            color=0xff0033
        )
        return await ctx.reply(embed=embed)

    u_data = names_data.get(str(target_id), {})
    embeds = _build_embed_pages(target_name, target_avatar, target_id, u_data, color)

    if len(embeds) == 1:
        return await ctx.reply(embed=embeds[0])

    view = NamesPaginator(ctx, embeds)
    msg = await ctx.reply(embed=embeds[0], view=view)
    view.message = msg
    return msg


async def setup(bot):
    @bot.hybrid_command(name=NAME, aliases=ALIASES, description=DESCRIPTION[:100])
    async def _command(ctx, *, user: str = None):
        await execute(ctx, user=user)

    @bot.tree.command(name='usernamehistory', description=DESCRIPTION[:100])
    async def _slash_uh(interaction: discord.Interaction, user: str = None):
        ctx = await bot.get_context(interaction)
        await execute(ctx, user=user)

    @bot.tree.command(name='uh', description=DESCRIPTION[:100])
    async def _slash_uh_short(interaction: discord.Interaction, user: str = None):
        ctx = await bot.get_context(interaction)
        await execute(ctx, user=user)

    async def on_user_update(before: discord.User, after: discord.User):
        try:
            if before.name != after.name:
                record_name_change(before.id, 'usernames', before.name)
            before_global = getattr(before, 'global_name', None)
            after_global = getattr(after, 'global_name', None)
            if before_global and before_global != after_global:
                record_name_change(before.id, 'displayNames', before_global)
            if before.avatar != after.avatar:
                record_pfp_change(before.id)
        except Exception:
            pass

    async def on_member_update(before: discord.Member, after: discord.Member):
        try:
            if before.nick and before.nick != after.nick:
                record_name_change(before.id, 'nicknames', before.nick)
        except Exception:
            pass

    bot.add_listener(on_user_update, 'on_user_update')
    bot.add_listener(on_member_update, 'on_member_update')
