import json
import os

import discord
from icons import ICONS

PINK = 0xFDBBF5


PARAM_SAMPLES = {
    "member": "@user",
    "member1": "@user",
    "member2": "@user2",
    "user": "@user",
    "target": "@user",
    "role": "@role",
    "channel": "#channel",
    "reason": "Going out",
    "sides": "6",
    "url": "https://example.com",
    "link": "https://example.com",
    "username": "username",
    "expr": "2+2",
    "color": "#ffb6c1",
    "question": "Will I win today?",
    "choice": "yes",
    "options": "pizza, burger, sushi",
    "text": "Hello world",
    "message": "Hello world",
    "content": "Hello world",
    "query": "hello",
    "input": "hello",
    "name": "example",
    "time": "10m",
    "duration": "10m",
    "amount": "10",
    "number": "10",
    "count": "10",
}


COMMAND_EXAMPLES = {
    "8ball": "Will I win today?",
    "alias": "add gg good game",
    "anime": "Naruto",
    "avatar": "@user",
    "badge": "@user",
    "boosterinfo": "@user",
    "botinvite": "@bot",
    "calculator": "2+2",
    "choose": "pizza, burger, sushi",
    "dice": "6",
    "grammar": "This are a test sentence",
    "help": "ban",
    "inrole": "@role",
    "inviteinfo": "discord.gg/debobot",
    "invitelink": "https://discord.gg/debobot",
    "joinage": "@user",
    "language": "es",
    "levels": "@user",
    "marry": "@user",
    "names": "@user",
    "pp": "@user",
    "prefix": "!",
    "profile": "@user",
    "quote": "some text",
    "remindme": "10m Take out the trash",
    "removexp": "@user 100",
    "rps": "rock",
    "screenshot": "https://example.com",
    "setlevel": "@user 5",
    "setxp": "@user 100",
    "ship": "@user1 @user2",
    "timezone": "Europe/London",
    "translate": "es Hello world",
    "userinfo": "@user",
    "usernamecheck": "coolname",
    "vcpermit": "@user",
    "poll": "Pizza? Yes No",
    "add": "@user",
    "antiinvite": "enable",
    "antilink": "enable",
    "antiraid": "threshold 5",
    "antispam": "setup 5",
    "autonuke": "1h",
    "autoresponder": "add hello Hi there",
    "autorole": "@role",
    "ban": "@user spamming",
    "blacklist": "123456789012345678",
    "componentsv2": "enable",
    "embed": "create {title: My Title} {description: Hello!}",
    "embedcolor": "#ffb6c1",
    "emoji": "list",
    "filter": "add badword",
    "firstmessage": "Welcome {user}!",
    "giveaway": "1h 1 Discord Nitro",
    "giveawayblacklist": "@user",
    "giveawayunblacklist": "@user",
    "honeypot": "setchannel #channel",
    "invoke": "ban message You have been banned",
    "jail": "@user",
    "jailrole": "@role",
    "kick": "@user spamming",
    "lock": "#channel",
    "logs": "set all #logs",
    "makepremium": "123456789012345678",
    "nick": "@user New Name",
    "premium": "123456789012345678",
    "purge": "10",
    "remove": "@user",
    "restore": "backup_id",
    "restrict": "ban @role",
    "r": "@user @role",
    "role": "@user @role",
    "roleinfo": "@role",
    "softban": "@user spamming",
    "strip": "@user",
    "ticket": "add category 123456789012345678 Support",
    "timeout": "@user 10m spamming",
    "unban": "123456789012345678",
    "unblacklist": "123456789012345678",
    "unjail": "@user",
    "unlock": "#channel",
    "vanity": "set sample text @role",
    "vanityinfo": "discord",
    "warn": "@user spamming",
    "warnings": "@user",
    "welcome": "text Welcome {user}!",
    "purifyblacklist": "123456789012345678",
    "purifyunblacklist": "123456789012345678",
    "fortnite": "stats Ninja",
    "gh": "user octocat",
    "github": "octocat",
    "instagram": "profile nasa",
    "pinterest": "cat wallpaper",
    "roblox": "user Roblox",
    "soundcloud": "artist daftpunk",
    "spotify": "track https://open.spotify.com/track/4uLU6hMCjMI75M1A2tKUQC",
    "telegram": "channel durov",
    "tiktok": "profile nasa",
    "twitter": "profile elonmusk",
    "valorant": "account TenZ#NA1",
    "youtube": "channel @MrBeast",
}


def get_prefix(bot):
    config = getattr(bot, "config", {})
    return config.get("defaultPrefix", ";") if isinstance(config, dict) else ";"


def get_help_prefixes(ctx):
    global_prefix = get_prefix(ctx.bot)
    guild_id = str(ctx.guild.id) if ctx.guild else None
    try:
        with open("./json/prefix-data.json", encoding="utf-8") as prefix_file:
            prefix_data = json.load(prefix_file)
    except (OSError, json.JSONDecodeError):
        prefix_data = {}

    server_prefix = prefix_data.get("guilds", {}).get(guild_id) if guild_id else None
    if server_prefix:
        return f"server: `{server_prefix}` • global: `{global_prefix}`"
    return f"global: `{global_prefix}`"


def get_support(bot):
    config = getattr(bot, "config", {})
    return (
        config.get("supportServer", "https://discord.gg/debobot")
        if isinstance(config, dict)
        else "https://discord.gg/debobot"
    )


def get_command_description(command):
    description = getattr(command, "help", None)

    if description:
        description = description.strip().split("\n")[0].strip()

        if description:
            return description

    description = getattr(command, "description", None)

    if description:
        return description.strip()

    return "No description available."


def format_usage(command, prefix):
    parts = [f"{prefix}{command.qualified_name}"]

    for name, param in command.clean_params.items():
        if param.required:
            parts.append(f"<{name}>")
        else:
            parts.append(f"[{name}]")

    return " ".join(parts)


def format_example(command, prefix):
    base = f"{prefix}{command.qualified_name}"

    explicit = getattr(command, "example", None)

    if explicit:
        explicit = str(explicit).strip()

        if explicit.startswith(prefix):
            return explicit

        return f"{base} {explicit}"

    name = command.qualified_name.lower()

    if name in COMMAND_EXAMPLES:
        extra = COMMAND_EXAMPLES[name]
        return f"{base} {extra}" if extra else base

    parts = [base]

    for param_name, param in command.clean_params.items():
        sample = PARAM_SAMPLES.get(param_name)

        if sample:
            parts.append(sample)
        elif param.required:
            parts.append(f"<{param_name}>")

    extra = " ".join(parts[1:])

    if not extra and "args" in command.clean_params:
        description = get_command_description(command).lower()

        if any(word in description for word in ("someone", "a user", "user's", "member's")):
            extra = "@user"

    return f"{base} {extra}".strip()


def _is_jishaku_command(command):
    qualified_name = getattr(command, "qualified_name", "").lower()
    callback = getattr(command, "callback", command)
    module = getattr(callback, "__module__", "").lower()
    filename = getattr(getattr(callback, "__code__", None), "co_filename", "").lower()
    return (
        qualified_name.startswith(("jsk", "jishaku"))
        or module.startswith("jishaku")
        or "jishaku" in filename
    )


def find_command(bot, query):
    query = query.lower().strip()

    for command in bot.walk_commands():
        if getattr(command, "hidden", False) or _is_jishaku_command(command):
            continue

        if command.qualified_name.lower() == query:
            return command

        if command.name.lower() == query:
            return command

        for alias in getattr(command, "aliases", []):
            if alias.lower() == query:
                return command

    return None


def _load_json(path, default):
    try:
        with open(path, encoding="utf-8") as file:
            return json.load(file)
    except Exception:
        return default


def _guild_id(ctx):
    guild = getattr(ctx, "guild", None)
    return str(guild.id) if guild else None


def _page_header(command, prefix):
    aliases = getattr(command, "aliases", [])
    alias_text = ", ".join(prefix + alias for alias in aliases) or "None"

    return (
        f"## {ICONS['command']} `{prefix}{command.qualified_name}`\n"
        f"{ICONS['info']} {get_command_description(command)}\n\n"
        f"{ICONS['star']} **Aliases** > `{alias_text}`\n\n"
    )


def _role_list(role_ids):
    if not role_ids:
        return "None"

    return ", ".join(f"<@&{role_id}>" for role_id in role_ids)


def _antinuke_config(ctx):
    guild_id = _guild_id(ctx)
    data = _load_json("./json/antinuke-settings.json", {})
    config = data.get(guild_id) if guild_id else None
    defaults = {
        "enabled": False,
        "action": "ban",
        "whitelist": [],
        "log_channel": None,
        "thresholds": {
            "ban": 3,
            "kick": 3,
            "anti_bot": 1,
            "role_create": 3,
            "role_delete": 3,
            "server_update": 1,
            "channel_create": 3,
            "channel_delete": 3,
            "webhook_create": 3,
        },
    }

    merged = {**defaults, **(config or {})}
    merged["thresholds"] = {
        **defaults["thresholds"],
        **((config or {}).get("thresholds") or {}),
    }
    merged["whitelist"] = [str(item) for item in (merged.get("whitelist") or [])]

    return merged


def _antinuke_whitelist(ctx, whitelist):
    guild = getattr(ctx, "guild", None)
    entries = []

    for item in whitelist:
        try:
            item_id = int(item)
        except (TypeError, ValueError):
            entries.append(f"`{item}`")
            continue

        role = guild.get_role(item_id) if guild else None
        member = guild.get_member(item_id) if guild else None

        if role:
            entries.append(role.mention)
        elif member:
            entries.append(member.mention)
        else:
            entries.append(f"`{item}`")

    return ", ".join(entries) or "None"


def _antiraid_config(ctx):
    guild_id = _guild_id(ctx)
    data = _load_json("./json/antiraid-data.json", {})
    config = data.get(guild_id) if guild_id else None
    defaults = {
        "enabled": False,
        "threshold": 10,
        "minAge": 7,
        "action": "ban",
        "alertChannel": None,
    }

    return {**defaults, **(config or {})}


def _antispam_config(ctx):
    guild_id = _guild_id(ctx)
    data = _load_json("./json/antispam-data.json", {})
    config = data.get(guild_id) if guild_id else None
    defaults = {"enabled": False, "limit": 5, "whitelisted": []}

    return {**defaults, **(config or {})}


def _antilink_config(ctx, filename):
    guild_id = _guild_id(ctx)
    data = _load_json(filename, {})
    config = data.get(guild_id) if guild_id else None
    defaults = {"enabled": False, "whitelisted": []}

    return {**defaults, **(config or {})}


def _antinuke_pages(ctx, command, prefix):
    header = _page_header(command, prefix)
    config = _antinuke_config(ctx)
    log_channel = (
        f"<#{config['log_channel']}>" if config.get("log_channel") else "Not set"
    )
    whitelist = _antinuke_whitelist(ctx, config.get("whitelist", []))[:1024]

    overview = header + (
        "**Toggle protection**\n"
        f"`{prefix}antinuke enable` : Turn anti-nuke protection on\n"
        f"`{prefix}antinuke disable` : Turn anti-nuke protection off\n"
        f"`{prefix}antinuke` : View the current settings\n\n"
        "**Permission**\n"
        "> Requires **Administrator**.\n\n"
        "**Related commands**\n"
        f"`{prefix}antiraid` : Raid detection and join thresholds\n"
        f"`{prefix}antispam` : Message spam thresholds\n\n"
        "-# Use the `<` and `>` buttons to view the current thresholds and recommended setup."
    )

    thresholds = header + (
        "**Current settings**\n"
        f"**Status** > `{'Enabled' if config['enabled'] else 'Disabled'}`\n"
        f"**Punishment** > `{config['action']}`\n"
        f"**Log channel** > {log_channel}\n"
        f"**Whitelisted** > {whitelist}\n\n"
        "**Thresholds (per 60s)**\n"
        + "\n".join(
            f"**{key.replace('_', ' ').title()}** > `{value}`"
            for key, value in config["thresholds"].items()
        )
    )

    setup = header + (
        "**Recommended setup**\n"
        f"`{prefix}antinuke enable`\n"
        f"`{prefix}antinuke action ban`\n"
        f"`{prefix}antinuke threshold ban 3`\n"
        f"`{prefix}antinuke threshold channel_delete 2`\n"
        f"`{prefix}antinuke logchannel #logs`\n"
        f"`{prefix}antinuke whitelist @user`\n\n"
        "-# Lower thresholds mean stricter protection."
    )

    return [overview, thresholds, setup]


def _antiraid_pages(ctx, command, prefix):
    header = _page_header(command, prefix)
    config = _antiraid_config(ctx)
    alert = f"<#{config['alertChannel']}>" if config.get("alertChannel") else "Not set"

    setup = header + (
        "**Setup commands**\n"
        f"`{prefix}antiraid enable`: Enable anti-raid\n"
        f"`{prefix}antiraid disable`: Disable anti-raid\n"
        f"`{prefix}antiraid threshold <number>`: Joins allowed per 60 seconds\n"
        f"`{prefix}antiraid minage <days>`: Minimum account age\n"
        f"`{prefix}antiraid action <ban|kick|lockdown>`: Action when a raid is detected\n"
        f"`{prefix}antiraid alertchannel #channel`: Where raid alerts are sent\n"
        f"`{prefix}antiraid`: View current settings"
    )

    current = header + (
        "**Current settings**\n"
        f"**Status** > `{'Enabled' if config['enabled'] else 'Disabled'}`\n"
        f"**Join threshold** > `{config['threshold']} joins/60s`\n"
        f"**Minimum account age** > `{config['minAge']} days`\n"
        f"**Raid action** > `{config['action']}`\n"
        f"**Alert channel** > {alert}"
    )

    recommended = header + (
        "**Recommended values**\n"
        f"`{prefix}antiraid threshold 10`: 10 joins in 60 seconds\n"
        f"`{prefix}antiraid minage 7`: Accounts newer than 7 days are caught\n"
        f"`{prefix}antiraid action ban`: Ban detected raiders\n"
        f"`{prefix}antiraid alertchannel #logs`: Send alerts to a log channel"
    )

    return [setup, current, recommended]


def _antispam_pages(ctx, command, prefix):
    header = _page_header(command, prefix)
    config = _antispam_config(ctx)

    setup = header + (
        "**Setup commands**\n"
        f"`{prefix}antispam setup <2 to 20>`: Enable and set the message limit\n"
        f"`{prefix}antispam whitelist <roleID>`: Exempt a role from anti-spam\n"
        f"`{prefix}antispam disable`: Disable anti-spam\n"
        f"`{prefix}antispam`: View current settings"
    )

    current = header + (
        "**Current settings**\n"
        f"**Status** > `{'Enabled' if config['enabled'] else 'Disabled'}`\n"
        f"**Message limit** > `{config['limit']} messages/5s`\n"
        f"**Whitelisted roles** > {_role_list(config['whitelisted'])}"
    )

    recommended = header + (
        "**Recommended values**\n"
        f"`{prefix}antispam setup 5`: Delete after 5 messages in 5 seconds\n"
        f"`{prefix}antispam whitelist <roleID>`: Exempt staff or bots"
    )

    return [setup, current, recommended]


def _antilink_pages(ctx, command, prefix):
    header = _page_header(command, prefix)
    config = _antilink_config(ctx, "./json/antilink-data.json")

    setup = header + (
        "**Setup commands**\n"
        f"`{prefix}antilink enable`: Delete links from non-whitelisted members\n"
        f"`{prefix}antilink disable`: Disable anti-link\n"
        f"`{prefix}antilink whitelist <roleID>`: Exempt a role\n"
        f"`{prefix}antilink`: View current settings"
    )

    current = header + (
        "**Current settings**\n"
        f"**Status** > `{'Enabled' if config['enabled'] else 'Disabled'}`\n"
        f"**Whitelisted roles** > {_role_list(config['whitelisted'])}"
    )

    return [setup, current]


def _antiinvite_pages(ctx, command, prefix):
    header = _page_header(command, prefix)
    config = _antilink_config(ctx, "./json/antiinvite-data.json")

    setup = header + (
        "**Setup commands**\n"
        f"`{prefix}antiinvite enable`: Delete Discord invite links\n"
        f"`{prefix}antiinvite disable`: Disable anti-invite\n"
        f"`{prefix}antiinvite whitelist <roleID>`: Exempt a role\n"
        f"`{prefix}antiinvite unwhitelist <roleID>`: Remove a role exemption\n"
        f"`{prefix}antiinvite`: View current settings"
    )

    current = header + (
        "**Current settings**\n"
        f"**Status** > `{'Enabled' if config['enabled'] else 'Disabled'}`\n"
        f"**Whitelisted roles** > {_role_list(config['whitelisted'])}"
    )

    return [setup, current]


def _autonuke_pages(ctx, command, prefix):
    header = _page_header(command, prefix)

    setup = header + (
        "**Setup commands**\n"
        f"`{prefix}autonuke <1m to 24h>`: Nuke this channel on an interval\n"
        f"`{prefix}autonuke stop`: Stop auto-nuking this channel\n"
        f"`{prefix}autonuke remaining`: Show the time until the next nuke\n\n"
        "**Examples**\n"
        f"`{prefix}autonuke 30m`\n"
        f"`{prefix}autonuke 2h`\n"
        f"`{prefix}autonuke stop`"
    )

    notes = header + (
        "**Limits**\n"
        "> Minutes: **1m to 1440m** (24 hours)\n"
        "> Hours: **1h to 24h**\n\n"
        "**Permission**\n"
        "> Requires **Manage Channels**.\n\n"
        "**Note**\n"
        "> Auto-nuke deletes and recreates the channel, so all messages are removed."
    )

    return [setup, notes]


HELP_PAGE_BUILDERS = {
    "antinuke": _antinuke_pages,
    "antiraid": _antiraid_pages,
    "antispam": _antispam_pages,
    "antilink": _antilink_pages,
    "antiinvite": _antiinvite_pages,
    "autonuke": _autonuke_pages,
}


def _components_v2_available():
    return all(
        hasattr(discord.ui, name)
        for name in ("Container", "TextDisplay", "LayoutView")
    )


class OwnerOnlyHelpView(discord.ui.LayoutView):
    def __init__(self, ctx, **kwargs):
        super().__init__(**kwargs)
        self.owner_id = ctx.author.id

    async def interaction_check(self, interaction):
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message(
                "Only the person who opened this help menu can use its controls.",
                ephemeral=True,
            )
            return False
        return True


def _help_category(command):
    callback = getattr(command, "callback", command)
    filename = os.path.normcase(
        os.path.abspath(getattr(getattr(callback, "__code__", None), "co_filename", ""))
    ).replace("\\", "/")
    command_name = command.qualified_name.lower()
    if command_name.startswith("vc") or "voice" in command_name:
        return "voice"
    if "/socials/" in filename:
        return "socials"
    if "/roleplay/" in filename:
        return "fun"
    if "/moderation/" in filename or "/antinuke/" in filename:
        return "moderation"
    return "utility"


HELP_CATEGORIES = {
    "moderation": ("Moderation", "moderation"),
    "utility": ("Utility", "utility"),
    "socials": ("Socials", "socials"),
    "fun": ("Fun", "fun"),
    "voice": ("Voice", "voice"),
}


class PaginatedHelpView(OwnerOnlyHelpView):
    def __init__(self, ctx, command, pages, index=0):
        super().__init__(ctx, timeout=180)
        self.ctx = ctx
        self.command = command
        self.pages = pages
        self.index = max(0, min(index, len(pages) - 1))
        self._render()

    def _render(self):
        bot = self.ctx.bot
        avatar = bot.user.display_avatar.url if bot.user else None

        container = discord.ui.Container(accent_color=PINK)

        if avatar and hasattr(discord.ui, "Section") and hasattr(discord.ui, "Thumbnail"):
            container.add_item(
                discord.ui.Section(
                    discord.ui.TextDisplay(self.pages[self.index]),
                    accessory=discord.ui.Thumbnail(media=avatar)
                )
            )
        else:
            container.add_item(discord.ui.TextDisplay(self.pages[self.index]))

        row = discord.ui.ActionRow()

        previous = discord.ui.Button(
            style=discord.ButtonStyle.secondary,
            label="<",
            custom_id="help_previous",
            disabled=self.index == 0,
        )
        previous.callback = self._previous

        indicator = discord.ui.Button(
            style=discord.ButtonStyle.secondary,
            label=f"{self.index + 1}/{len(self.pages)}",
            custom_id="help_page",
            disabled=True,
        )

        following = discord.ui.Button(
            style=discord.ButtonStyle.secondary,
            label=">",
            custom_id="help_next",
            disabled=self.index == len(self.pages) - 1,
        )
        following.callback = self._next

        row.add_item(previous)
        row.add_item(indicator)
        row.add_item(following)
        container.add_item(row)

        self.add_item(container)

    async def _previous(self, interaction):
        await interaction.response.edit_message(
            view=PaginatedHelpView(self.ctx, self.command, self.pages, self.index - 1)
        )

    async def _next(self, interaction):
        await interaction.response.edit_message(
            view=PaginatedHelpView(self.ctx, self.command, self.pages, self.index + 1)
        )


async def _build_main_view(ctx, page="home", page_index=0):
    bot = ctx.bot
    avatar = bot.user.display_avatar.url if bot.user else None
    profile = bot.user
    if bot.user:
        try:
            profile = await bot.fetch_user(bot.user.id)
        except (discord.HTTPException, AttributeError):
            pass
    banner_asset = getattr(profile, "banner", None)
    banner = banner_asset.url if banner_asset else None
    prefix = get_prefix(bot)

    bot_name = "Debo Help"
    visible_commands = [
        command for command in bot.walk_commands()
        if not getattr(command, "hidden", False) and not _is_jishaku_command(command)
    ]
    command_count = len(visible_commands)
    grouped_commands = {category: [] for category in HELP_CATEGORIES}
    for command in visible_commands:
        grouped_commands[_help_category(command)].append(command)
    commands_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    module_count = sum(
        1
        for entry in os.scandir(commands_dir)
        if entry.is_dir() and any(
            file.name.endswith(".py") and file.name != "__init__.py"
            for file in os.scandir(entry.path)
        )
    )

    categories = (
        f"{ICONS['info']} **Prefix** {get_help_prefixes(ctx)}\n"
        f"{ICONS['command']} **Commands** `{command_count}`\n"
        f"{ICONS['star']} **Modules** `{module_count}`\n\n"
        + "\n".join(
            f"{ICONS[icon]} **{label}:** `{len(grouped_commands[key])}`"
            for key, (label, icon) in HELP_CATEGORIES.items()
        )
    )

    embed_header = (
        f"**{bot_name}**\n"
        f"Experience seamless server management and community engagement with Debo.\n\n"
        f"{categories}\n\n"
        f"> **Parameters** with `(...)` = required\n"
        f"> **Parameters** with `[...]` = optional\n"
        f"> **Please use `{prefix}help <command>` with the command you want.**"
    )

    if _components_v2_available():
        container = discord.ui.Container(accent_color=PINK)

        if banner and hasattr(discord.ui, "MediaGallery"):
            container.add_item(
                discord.ui.MediaGallery().add_item(media=banner)
            )

        if page in HELP_CATEGORIES:
            label, category_icon = HELP_CATEGORIES[page]
            category_commands = sorted(
                grouped_commands[page],
                key=lambda command: command.qualified_name.lower(),
            )
            heading = discord.ui.TextDisplay(
                f"## {ICONS[category_icon]} {label} Commands\n"
                f"{len(category_commands)} commands"
            )
            command_names = [
                f"{prefix}{command.qualified_name}"
                for command in category_commands
            ] or [f"No {label.lower()} commands found."]
            command_pages = []
            current_page = []
            current_length = 0
            for name in command_names:
                added_length = len(name) + (1 if current_page else 0)
                if current_page and current_length + added_length > 3400:
                    command_pages.append(" ".join(current_page))
                    current_page = []
                    current_length = 0
                    added_length = len(name)
                current_page.append(name)
                current_length += added_length
            if current_page:
                command_pages.append(" ".join(current_page))
            page_index = max(0, min(page_index, len(command_pages) - 1))
        else:
            heading = discord.ui.TextDisplay(
                f"## {ICONS['home']} {bot_name}\n"
                "Experience seamless server management and community engagement with Debo."
            )
        if avatar and hasattr(discord.ui, "Section") and hasattr(discord.ui, "Thumbnail"):
            container.add_item(
                discord.ui.Section(
                    heading,
                    accessory=discord.ui.Thumbnail(media=avatar),
                )
            )
        else:
            container.add_item(heading)

        if page in HELP_CATEGORIES:
            container.add_item(discord.ui.TextDisplay(
                f"```\n{command_pages[page_index]}\n```"
            ))
            if len(command_pages) > 1:
                container.add_item(discord.ui.TextDisplay(
                    f"-# Page {page_index + 1} of {len(command_pages)}"
                ))
                previous = discord.ui.Button(
                    label="Previous",
                    style=discord.ButtonStyle.secondary,
                    disabled=page_index == 0,
                )
                following = discord.ui.Button(
                    label="Next",
                    style=discord.ButtonStyle.secondary,
                    disabled=page_index == len(command_pages) - 1,
                )

                async def previous_page(interaction):
                    await interaction.response.edit_message(
                        **await _build_main_view(ctx, page, page_index - 1)
                    )

                async def next_page(interaction):
                    await interaction.response.edit_message(
                        **await _build_main_view(ctx, page, page_index + 1)
                    )

                previous.callback = previous_page
                following.callback = next_page
                page_controls = discord.ui.ActionRow()
                page_controls.add_item(previous)
                page_controls.add_item(following)
                container.add_item(page_controls)
        else:
            container.add_item(discord.ui.TextDisplay(categories))
            container.add_item(
                discord.ui.TextDisplay(
                    f"> **Parameters** with `(...)` = required\n"
                    f"> **Parameters** with `[...]` = optional\n"
                    f"> **Please use `{prefix}help <command>` with the command you want.**"
                )
            )

        class HelpView(OwnerOnlyHelpView):
            pass

        view = HelpView(ctx, timeout=180)

        menu = discord.ui.Select(
            placeholder="Choose a help section",
            options=[
                discord.SelectOption(
                    label="Home",
                    value="home",
                    emoji=discord.PartialEmoji.from_str(ICONS["home"]),
                    default=page == "home",
                ),
                *[
                    discord.SelectOption(
                        label=label,
                        value=key,
                        emoji=discord.PartialEmoji.from_str(ICONS[icon]),
                        default=page == key,
                    )
                    for key, (label, icon) in HELP_CATEGORIES.items()
                ],
            ],
            custom_id="help_section_select",
        )

        async def select_section(interaction):
            await interaction.response.edit_message(
                **await _build_main_view(ctx, menu.values[0], 0)
            )

        menu.callback = select_section
        container.add_item(discord.ui.ActionRow(menu))
        view.add_item(container)
        return {"view": view}

    embed = discord.Embed(description=embed_header.replace("-# ", ""), color=PINK)

    if avatar:
        embed.set_thumbnail(url=avatar)
    if banner:
        embed.set_image(url=banner)

    return {"embed": embed}


def _build_command_view(ctx, command):
    bot = ctx.bot
    avatar = bot.user.display_avatar.url if bot.user else None
    prefix = get_prefix(bot)

    page_builder = HELP_PAGE_BUILDERS.get(command.qualified_name.lower())

    if page_builder:
        pages = page_builder(ctx, command, prefix)

        if _components_v2_available():
            return {"view": PaginatedHelpView(ctx, command, pages)}

        embed = discord.Embed(
            title=f"{prefix}{command.qualified_name}",
            description="\n\n".join(pages)[:4096].replace("-# ", ""),
            color=PINK,
        )

        if avatar:
            embed.set_thumbnail(url=avatar)

        return {"embed": embed}

    usage = format_usage(command, prefix)
    example = format_example(command, prefix)
    description = get_command_description(command)

    aliases = getattr(command, "aliases", [])
    alias_text = ", ".join(prefix + alias for alias in aliases) or "None"

    body = (
        f"## {ICONS['command']} `{prefix}{command.qualified_name}`\n"
        f"{ICONS['info']} {description}\n\n"
        f"{ICONS['star']} **Aliases** > `{alias_text}`\n"
        f"**Usage**\n"
        f"```\n"
        f"Syntax: {usage}\n"
        f"Example: {example}\n"
        f"```"
    )

    if _components_v2_available():
        container = discord.ui.Container(accent_color=PINK)

        if avatar and hasattr(discord.ui, "Section") and hasattr(discord.ui, "Thumbnail"):
            container.add_item(
                discord.ui.Section(
                    discord.ui.TextDisplay(body),
                    accessory=discord.ui.Thumbnail(media=avatar)
                )
            )
        else:
            container.add_item(discord.ui.TextDisplay(body))

        class CommandView(discord.ui.LayoutView):
            pass

        view = CommandView()
        view.add_item(container)
        return {"view": view}

    embed = discord.Embed(
        title=f"{prefix}{command.qualified_name}",
        description=(
            f"> {description}\n\n"
            f"**Aliases** > `{alias_text}`\n"
            f"**Usage**\n"
            f"```\n"
            f"Syntax: {usage}\n"
            f"Example: {example}\n"
            f"```"
        ),
        color=PINK,
    )

    if avatar:
        embed.set_thumbnail(url=avatar)

    return {"embed": embed}


async def execute(ctx, *args):
    if not args:
        return await ctx.reply(**await _build_main_view(ctx))

    query = " ".join(args)
    command = find_command(ctx.bot, query)

    if command is None:
        prefix = get_prefix(ctx.bot)

        return await ctx.reply(
            content=(
                f"Command `{query}` was not found.\n"
                f"Use `{prefix}help` to open the help menu."
            )
        )

    await ctx.reply(**_build_command_view(ctx, command))


name = "help"
aliases = ["h"]
description = "Shows the bot help menu"
