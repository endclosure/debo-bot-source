import discord
import random

name = 'pp'
aliases = []
description = "Check someone's pp size"

async def execute(ctx, member: discord.Member = None):
    target = member or ctx.author
    await ctx.reply(f"🍆 **{target.display_name}'s pp:** `{random.randint(0, 20)}cm`")
