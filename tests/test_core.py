from grok_discord.core import BotBrain, RateLimiter, split_message


class Fake:
    def __init__(self):
        self.calls = []

    def chat(self, messages, **kw):
        self.calls.append(messages)
        return f"reply {len(self.calls)}"


def test_ignores_normal_messages():
    assert BotBrain(Fake()).handle("c", "u", "hello there") is None


def test_ask_and_memory():
    f = Fake()
    b = BotBrain(f)
    assert b.handle("c", "lowe", "!ask hi") == ["reply 1"]
    b.handle("c", "lowe", "!ask again")
    assert len(f.calls[1]) == 4  # system + previous user + previous assistant + new user


def test_persona_switch():
    f = Fake()
    b = BotBrain(f)
    assert "space" in b.handle("c", "u", "!persona space")[0]
    b.handle("c", "u", "!ask rockets?")
    assert "rocket scientist" in f.calls[0][0]["content"]
    assert "Unknown" in b.handle("c", "u", "!persona pirate")[0]


def test_reset():
    b = BotBrain(Fake())
    b.handle("c", "u", "!ask x")
    b.handle("c", "u", "!reset")
    assert len(b.memory["c"]) == 0


def test_rate_limiter_window():
    t = [0.0]
    rl = RateLimiter(limit=2, window=10, clock=lambda: t[0])
    assert rl.allow("a") and rl.allow("a") and not rl.allow("a")
    t[0] = 11
    assert rl.allow("a")


def test_split_message():
    parts = split_message("line\n" * 1000, limit=2000)
    assert all(len(p) <= 2000 for p in parts) and len(parts) == 3
