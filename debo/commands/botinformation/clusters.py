import asyncio
import json
import os
from datetime import datetime, timezone

import discord


CHANNEL_ID = 1573522542147407923
STATE_FILE = "./json/cluster-status.json"
UPDATE_INTERVAL = 60


def _load_message_id():
    try:
        with open(STATE_FILE, encoding="utf-8") as state_file:
            data = json.load(state_file)
        return int(data["message_id"])
    except (OSError, ValueError, KeyError, json.JSONDecodeError, TypeError):
        return None


def _save_message_id(message_id):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as state_file:
        json.dump({"channel_id": CHANNEL_ID, "message_id": str(message_id)}, state_file, indent=2)


def _cluster_stats(bot):
    shards = getattr(bot, "shards", None)
    if shards:
        result = []
        for shard_id, shard in sorted(shards.items()):
            guilds = [guild for guild in bot.guilds if getattr(guild, "shard_id", shard_id) == shard_id]
            result.append({
                "id": shard_id,
                "servers": len(guilds),
                "members": sum(guild.member_count or 0 for guild in guilds),
                "ping": round(getattr(shard, "latency", 0) * 1000),
                "status": "Online",
            })
        return result

    try:
        import api
        reported_shards = api._cached_shards
    except (ImportError, AttributeError):
        reported_shards = []

    if reported_shards:
        return [
            {
                "id": shard.get("id", index),
                "servers": int(shard.get("guilds", shard.get("servers", 0)) or 0),
                "members": int(shard.get("users", shard.get("members", 0)) or 0),
                "ping": round(float(shard.get("ping", shard.get("latency", 0)) or 0)),
                "status": str(shard.get("status", "Online")).capitalize(),
            }
            for index, shard in enumerate(reported_shards)
        ]

    return [{
        "id": getattr(bot, "shard_id", None) or 0,
        "servers": len(bot.guilds),
        "members": sum(guild.member_count or 0 for guild in bot.guilds),
        "ping": round(bot.latency * 1000) if bot.is_ready() else 0,
        "status": "Online" if bot.is_ready() else "Offline",
    }]


def _build_view(bot):
    clusters = _cluster_stats(bot)
    servers = sum(cluster["servers"] for cluster in clusters)
    members = sum(cluster["members"] for cluster in clusters)
    pings = [cluster["ping"] for cluster in clusters if cluster["ping"] > 0]
    average_ping = round(sum(pings) / len(pings)) if pings else 0

    container = discord.ui.Container(accent_color=0xfdbbf5)
    container.add_item(discord.ui.TextDisplay("## Debo Cluster Status"))
    container.add_item(discord.ui.TextDisplay(
        f"**Servers:** {servers:,} | **Total members:** {members:,} | "
        f"**Ping:** {average_ping} ms"
    ))
    container.add_item(discord.ui.Separator())

    cluster_lines = [
        f"**Cluster {cluster['id']} - {cluster['status']}** - "
        f"{cluster['servers']:,} servers | {cluster['members']:,} members | "
        f"{cluster['ping']} ms ping"
        for cluster in clusters
    ]
    if cluster_lines:
        container.add_item(discord.ui.TextDisplay("\n".join(cluster_lines)))
    container.add_item(discord.ui.TextDisplay(
        f"-# Updated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}"
    ))

    class ClusterStatusView(discord.ui.LayoutView):
        pass

    view = ClusterStatusView(timeout=None)
    view.add_item(container)
    return view


async def _get_channel(bot):
    channel = bot.get_channel(CHANNEL_ID)
    if channel is None:
        try:
            channel = await bot.fetch_channel(CHANNEL_ID)
        except discord.HTTPException:
            return None
    return channel if hasattr(channel, "send") else None


async def update_status_message(bot):
    channel = await _get_channel(bot)
    if channel is None:
        print(f"[Clusters] Cannot access status channel {CHANNEL_ID}.")
        return

    view = _build_view(bot)
    message_id = _load_message_id()
    if message_id:
        try:
            message = await channel.fetch_message(message_id)
            await message.edit(embed=None, view=view)
            return
        except discord.NotFound:
            pass
        except discord.HTTPException as error:
            print(f"[Clusters] Failed to edit status message: {error}")
            return

    try:
        message = await channel.send(view=view)
        _save_message_id(message.id)
    except discord.HTTPException as error:
        print(f"[Clusters] Failed to send status message: {error}")


async def _status_loop(bot):
    await bot.wait_until_ready()
    while not bot.is_closed():
        await update_status_message(bot)
        await asyncio.sleep(UPDATE_INTERVAL)


async def setup(bot):
    task = getattr(bot, "_cluster_status_task", None)
    if task is None or task.done():
        bot._cluster_status_task = asyncio.create_task(_status_loop(bot))
