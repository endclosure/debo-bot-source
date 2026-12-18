import discord
import asyncio
from discord import app_commands
from discord.ext import commands

from commands.embeds import make_embed
from commands.storage import load_store, save_store


class Vanity(commands.GroupCog, group_name="vanity", group_description="Manage custom status roles"):
    def __init__(self, bot):
        self.bot = bot
        self.data = load_store("vanitys.json")
        self.scanned_guilds = set()

    def settings(self, guild_id):
        return self.data.setdefault(str(guild_id), {})

    def schedule_scan(self, guild):
        self.scanned_guilds.discard(str(guild.id))
        asyncio.create_task(self.scan_guild(guild))

    async def update_member(self, member, notify=True):
        settings = self.settings(member.guild.id)
        if not settings.get("vanity_enabled") or not settings.get("vanity_role_id"):
            return

        role = member.guild.get_role(int(settings["vanity_role_id"]))
        if role is None:
            return

        target = settings.get("vanity_text", "").casefold()
        matches = bool(target) and any(
            isinstance(activity, discord.CustomActivity)
            and activity.name
            and target in activity.name.casefold()
            for activity in member.activities
        )
        has_role = role in member.roles
        if matches and not has_role:
            await member.add_roles(role, reason="Vanity status role")
            if notify:
                await self.send_award_notice(member, role)
        elif not matches and has_role:
            await member.remove_roles(role, reason="Vanity status role no longer matches")

    async def send_award_notice(self, member, role):
        channel_id = self.settings(member.guild.id).get("vanity_award_channel_id")
        channel = member.guild.get_channel(int(channel_id)) if channel_id else None
        if channel:
            settings = self.settings(member.guild.id)
            thank_you_text = settings.get(
                "vanity_thank_you_text",
                "Thank you {user} for repping {text}! You received {role}.",
            )
            message = (
                thank_you_text
                .replace("{user}", member.mention)
                .replace("{role}", role.mention)
                .replace("{text}", settings.get("vanity_text", ""))
            )
            embed = make_embed(
                self.bot,
                "Thank You",
                message,
            )
            await channel.send(embed=embed, allowed_mentions=discord.AllowedMentions.none())

    @app_commands.command(name="text", description="Set the text members need in their custom status")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def set_text(self, interaction: discord.Interaction, text: app_commands.Range[str, 1, 128]):
        settings = self.settings(interaction.guild_id)
        settings["vanity_text"] = text
        save_store("vanitys.json", self.data)
        self.schedule_scan(interaction.guild)
        await interaction.response.send_message(
            embed=make_embed(self.bot, "Vanity Updated", f"Status text set to **{discord.utils.escape_markdown(text)}**."),
            ephemeral=True,
        )

    @app_commands.command(name="role", description="Choose the role given to matching members")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def set_role(self, interaction: discord.Interaction, role: discord.Role):
        settings = self.settings(interaction.guild_id)
        settings["vanity_role_id"] = role.id
        save_store("vanitys.json", self.data)
        self.schedule_scan(interaction.guild)
        await interaction.response.send_message(
            embed=make_embed(self.bot, "Vanity Updated", f"Reward role set to {role.mention}."),
            ephemeral=True,
        )

    @app_commands.command(name="award", description="Set the channel for vanity role award notices")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def set_award_channel(self, interaction: discord.Interaction, channel: discord.TextChannel):
        settings = self.settings(interaction.guild_id)
        settings["vanity_award_channel_id"] = channel.id
        save_store("vanitys.json", self.data)
        await interaction.response.send_message(
            embed=make_embed(self.bot, "Vanity Award Channel Set", f"Award notices will be sent to {channel.mention}."),
            ephemeral=True,
        )

    @app_commands.command(name="thankyou", description="Set the message shown when someone earns the vanity role")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def set_thank_you(self, interaction: discord.Interaction, text: app_commands.Range[str, 1, 1000]):
        settings = self.settings(interaction.guild_id)
        settings["vanity_thank_you_text"] = text
        save_store("vanitys.json", self.data)
        await interaction.response.send_message(
            embed=make_embed(
                self.bot,
                "Vanity Thank-You Message Set",
                f"{discord.utils.escape_markdown(text)}\n\nUse `{{user}}` for the member, `{{role}}` for the awarded role, and `{{text}}` for the vanity text.",
            ),
            ephemeral=True,
        )

    @app_commands.command(name="enable", description="Enable custom status role checks")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def enable(self, interaction: discord.Interaction):
        settings = self.settings(interaction.guild_id)
        settings["vanity_enabled"] = True
        save_store("vanitys.json", self.data)
        self.schedule_scan(interaction.guild)
        await interaction.response.send_message(
            embed=make_embed(self.bot, "Vanity Enabled", "Custom status role checks are now enabled."),
            ephemeral=True,
        )

    @app_commands.command(name="disable", description="Disable custom status role checks")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def disable(self, interaction: discord.Interaction):
        settings = self.settings(interaction.guild_id)
        settings["vanity_enabled"] = False
        save_store("vanitys.json", self.data)
        await interaction.response.send_message(
            embed=make_embed(self.bot, "Vanity Disabled", "Custom status role checks are now disabled."),
            ephemeral=True,
        )

    @commands.Cog.listener()
    async def on_presence_update(self, before, after):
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
        if not settings.get("vanity_enabled") or not settings.get("vanity_role_id") or not settings.get("vanity_text"):
            return

        self.scanned_guilds.add(guild_id)
        try:
            async for member in guild.fetch_members(limit=None):
                await self.update_member(member, notify=False)
        except discord.HTTPException:
            self.scanned_guilds.discard(guild_id)
            raise

    async def interaction_error(self, interaction, error):
        if isinstance(error, app_commands.MissingPermissions):
            message = "You need the **Manage Server** permission to use this command."
        elif isinstance(error, app_commands.CommandInvokeError):
            message = "The command failed. Check the bot's role position and permissions."
        else:
            message = "This command could not be completed."
        embed = make_embed(self.bot, "Vanity Command Error", message)
        if interaction.response.is_done():
            await interaction.followup.send(embed=embed, ephemeral=True)
        else:
            await interaction.response.send_message(embed=embed, ephemeral=True)

    async def cog_app_command_error(self, interaction, error):
        await self.interaction_error(interaction, error)


async def setup(bot):
    await bot.add_cog(Vanity(bot))
