import discord
import asyncio
from discord import app_commands
from discord.ext import commands

from commands.embeds import make_embed
from commands.storage import load_store, save_store


class GuildTag(commands.GroupCog, group_name="guildtag", group_description="Manage server tag roles"):
    def __init__(self, bot):
        self.bot = bot
        self.data = load_store("guildtag.json")
        self.scanned_guilds = set()

    def settings(self, guild_id):
        return self.data.setdefault(str(guild_id), {})

    def schedule_scan(self, guild):
        self.scanned_guilds.discard(str(guild.id))
        asyncio.create_task(self.scan_guild(guild))

    async def update_member(self, member, notify=True):
        settings = self.settings(member.guild.id)
        role_id = settings.get("guild_tag_role_id")
        if not settings.get("guild_tag_enabled") or not role_id:
            return

        role = member.guild.get_role(int(role_id))
        if role is None:
            return

        primary_guild = getattr(member, "primary_guild", None)
        if primary_guild is None:
            return
        primary_guild_id = getattr(primary_guild, "id", None)
        tag_matches = bool(
            getattr(primary_guild, "identity_enabled", False)
            and str(primary_guild_id or "") == str(member.guild.id)
        )
        has_role = role in member.roles
        if tag_matches and not has_role:
            await member.add_roles(role, reason="Guild tag role")
            if notify:
                await self.send_award_notice(member, role)
        elif not tag_matches and has_role:
            await member.remove_roles(role, reason="Guild tag no longer matches")

    async def send_award_notice(self, member, role):
        channel_id = self.settings(member.guild.id).get("guild_tag_award_channel_id")
        channel = member.guild.get_channel(int(channel_id)) if channel_id else None
        if channel:
            thank_you_text = self.settings(member.guild.id).get(
                "guild_tag_thank_you_text",
                "Thank you {user} for using our server tag! You received {role}.",
            )
            message = thank_you_text.replace("{user}", member.mention).replace("{role}", role.mention)
            embed = make_embed(
                self.bot,
                "Thank You",
                message,
            )
            await channel.send(embed=embed)

    @app_commands.command(name="text", description="Set the thank-you message for server tag role awards")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def set_text(self, interaction: discord.Interaction, text: app_commands.Range[str, 1, 1000]):
        settings = self.settings(interaction.guild_id)
        settings["guild_tag_thank_you_text"] = text
        save_store("guildtag.json", self.data)
        await interaction.response.send_message(
            embed=make_embed(
                self.bot,
                "Thank-You Message Set",
                f"Server tag award message set to:\n{discord.utils.escape_markdown(text)}\n\nUse `{{user}}` for the member and `{{role}}` for the awarded role.",
            ),
            ephemeral=True,
        )

    @app_commands.command(name="award", description="Set the channel for server tag role award notices")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def set_award_channel(self, interaction: discord.Interaction, channel: discord.TextChannel):
        settings = self.settings(interaction.guild_id)
        settings["guild_tag_award_channel_id"] = channel.id
        save_store("guildtag.json", self.data)
        await interaction.response.send_message(
            embed=make_embed(self.bot, "Server Tag Award Channel Set", f"Award notices will be sent to {channel.mention}."),
            ephemeral=True,
        )

    @app_commands.command(name="role", description="Choose the role given to members with this server tag")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def set_role(self, interaction: discord.Interaction, role: discord.Role):
        settings = self.settings(interaction.guild_id)
        settings["guild_tag_role_id"] = role.id
        save_store("guildtag.json", self.data)
        self.schedule_scan(interaction.guild)
        await interaction.response.send_message(
            embed=make_embed(self.bot, "Server Tag Updated", f"Reward role set to {role.mention}."),
            ephemeral=True,
        )

    @app_commands.command(name="enable", description="Enable server tag role checks")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def enable(self, interaction: discord.Interaction):
        settings = self.settings(interaction.guild_id)
        settings["guild_tag_enabled"] = True
        save_store("guildtag.json", self.data)
        self.schedule_scan(interaction.guild)
        await interaction.response.send_message(
            embed=make_embed(
                self.bot,
                "Server Tag Checks Enabled",
                "Settings are enabled. Discord does not reliably send bots server tag changes, so role updates may not occur.",
            ),
            ephemeral=True,
        )

    @app_commands.command(name="disable", description="Disable server tag role checks")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def disable(self, interaction: discord.Interaction):
        settings = self.settings(interaction.guild_id)
        settings["guild_tag_enabled"] = False
        save_store("guildtag.json", self.data)
        await interaction.response.send_message(
            embed=make_embed(self.bot, "Server Tag Checks Disabled", "Server tag role checks are now disabled."),
            ephemeral=True,
        )

    @commands.Cog.listener()
    async def on_member_update(self, before, after):
        await self.update_member(after)

    @commands.Cog.listener()
    async def on_ready(self):
        for guild in self.bot.guilds:
            await self.scan_guild(guild)

    @commands.Cog.listener()
    async def on_guild_join(self, guild):
        await self.scan_guild(guild)

    async def scan_guild(self, guild):
        guild_id = str(guild.id)
        settings = self.settings(guild.id)
        if guild_id in self.scanned_guilds:
            return
        if not settings.get("guild_tag_enabled") or not settings.get("guild_tag_role_id"):
            return

        self.scanned_guilds.add(guild_id)
        try:
            async for member in guild.fetch_members(limit=None):
                await self.update_member(member, notify=False)
        except discord.HTTPException:
            self.scanned_guilds.discard(guild_id)
            raise

    async def cog_app_command_error(self, interaction, error):
        if isinstance(error, app_commands.MissingPermissions):
            message = "You need the **Manage Server** permission to use this command."
        else:
            message = "The command failed. Check the bot's role position and permissions."
        embed = make_embed(self.bot, "Server Tag Command Error", message)
        if interaction.response.is_done():
            await interaction.followup.send(embed=embed, ephemeral=True)
        else:
            await interaction.response.send_message(embed=embed, ephemeral=True)


async def setup(bot):
    await bot.add_cog(GuildTag(bot))
