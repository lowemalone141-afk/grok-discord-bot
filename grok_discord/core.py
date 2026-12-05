"""Platform-independent bot logic: commands, per-channel memory and rate limiting."""
from __future__ import annotations

import time
from collections import defaultdict, deque
from dataclasses import dataclass, field
from typing import Callable

from .grok import GrokClient

PERSONAS = {
    "default": "You are Grok, a witty and helpful assistant in a Discord server. Keep answers under 1800 characters.",
    "space": "You are a rocket scientist who loves SpaceX and explains space topics with enthusiasm and accuracy.",
    "coder": "You are a senior developer. Answer with short explanations and code blocks.",
    "es": "Eres un asistente útil que siempre responde en español.",
}
HELP = ("**Commands**\n`!ask <question>` – ask Grok\n`!persona <name>` – switch persona "
        f"({', '.join(PERSONAS)})\n`!reset` – clear channel memory\n`!help` – this message")
DISCORD_LIMIT = 2000


class RateLimiter:
    """Sliding-window limit: max `limit` requests per `window` seconds per user."""

    def __init__(self, limit: int = 5, window: float = 60.0, clock: Callable[[], float] = time.monotonic):
        self.limit, self.window, self.clock = limit, window, clock
        self.hits: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, user: str) -> bool:
        now = self.clock()
        q = self.hits[user]
        while q and now - q[0] >= self.window:
            q.popleft()
        if len(q) >= self.limit:
            return False
        q.append(now)
        return True


def split_message(text: str, limit: int = DISCORD_LIMIT) -> list[str]:
    """Split a long reply into Discord-sized messages, preferring line breaks."""
    parts = []
    while len(text) > limit:
        cut = text.rfind("\n", 0, limit)
        cut = cut if cut > limit // 2 else limit
        parts.append(text[:cut])
        text = text[cut:].lstrip("\n")
    if text:
        parts.append(text)
    return parts


@dataclass
class BotBrain:
    client: GrokClient
    history_len: int = 10
    limiter: RateLimiter = field(default_factory=RateLimiter)
    memory: dict[str, deque] = field(default_factory=dict)
    persona: dict[str, str] = field(default_factory=dict)

    def _mem(self, channel: str) -> deque:
        return self.memory.setdefault(channel, deque(maxlen=self.history_len))

    def handle(self, channel: str, user: str, text: str) -> list[str] | None:
        """Return reply messages, or None if the message is not for the bot."""
        text = text.strip()
        if not text.startswith("!"):
            return None
        cmd, _, arg = text[1:].partition(" ")
        cmd, arg = cmd.lower(), arg.strip()
        if cmd == "help":
            return [HELP]
        if cmd == "reset":
            self._mem(channel).clear()
            return ["🧹 Memory cleared for this channel."]
        if cmd == "persona":
            if arg not in PERSONAS:
                return [f"Unknown persona. Choose: {', '.join(PERSONAS)}"]
            self.persona[channel] = arg
            return [f"🎭 Persona set to **{arg}**."]
        if cmd == "ask":
            if not arg:
                return ["Usage: `!ask <question>`"]
            if not self.limiter.allow(user):
                return ["⏳ Slow down a little — try again in a minute."]
            mem = self._mem(channel)
            system = PERSONAS[self.persona.get(channel, "default")]
            messages = [{"role": "system", "content": system}, *mem, {"role": "user", "content": f"{user}: {arg}"}]
            reply = self.client.chat(messages, temperature=0.7)
            mem.append({"role": "user", "content": f"{user}: {arg}"})
            mem.append({"role": "assistant", "content": reply})
            return split_message(reply)
        return None
