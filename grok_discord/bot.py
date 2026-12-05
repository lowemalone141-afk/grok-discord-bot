"""Discord adapter. Run: DISCORD_TOKEN=... XAI_API_KEY=... python -m grok_discord.bot"""
from __future__ import annotations

import asyncio
import os

import discord

from .core import BotBrain
from .grok import GrokClient, GrokError


def main() -> None:
    intents = discord.Intents.default()
    intents.message_content = True
    client = discord.Client(intents=intents)
    brain = BotBrain(GrokClient())

    @client.event
    async def on_ready():
        print(f"Logged in as {client.user}")

    @client.event
    async def on_message(message: discord.Message):
        if message.author.bot:
            return
        try:
            async with message.channel.typing():
                replies = await asyncio.to_thread(brain.handle, str(message.channel.id),
                                                  message.author.display_name, message.content)
        except GrokError as e:
            replies = [f"⚠️ Grok error: {e}"]
        for r in replies or []:
            await message.channel.send(r)

    client.run(os.environ["DISCORD_TOKEN"])


if __name__ == "__main__":
    main()
