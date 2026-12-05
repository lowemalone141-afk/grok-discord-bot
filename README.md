# grok-discord-bot

A Discord bot that brings **xAI Grok** into your server. It remembers the conversation per channel, has switchable personas, and rate-limits users so your API bill stays under control.

## Features

- `!ask` – chat with Grok, with per-channel conversation memory
- `!persona default|space|coder|es` – switch personality (the `es` persona always answers in Spanish)
- `!reset` – clear the channel's memory
- Sliding-window rate limiter per user (5 requests/min by default)
- Splits long answers into multiple 2000-character Discord messages
- Bot logic is separate from Discord (`core.py`), so it's easy to test or move to another platform

## Quick start

1. Create an application and bot at <https://discord.com/developers/applications>, enable **Message Content Intent**, and invite it to your server.
2. Run it:

```bash
git clone https://github.com/lowemalone141-afk/grok-discord-bot
cd grok-discord-bot
pip install -r requirements.txt
export DISCORD_TOKEN="your-bot-token"
export XAI_API_KEY="your-xai-key"
python -m grok_discord.bot
```

## Example

```text
lowe:  !persona space
bot:   🎭 Persona set to space.
lowe:  !ask why does Starship use methane?
bot:   Methane (CH4) burns cleaner than RP-1, so less coking in the engines, which helps reuse.
       It can also be made on Mars from CO2 and water (Sabatier reaction)…
```

## Configuration

| Variable | Default | Description |
|---|---|---|
| `XAI_API_KEY` | – | Your xAI API key from https://console.x.ai (required for Grok features) |
| `GROK_MODEL` | `grok-4` | Grok model to use |
| `XAI_BASE_URL` | `https://api.x.ai/v1` | API base URL |
| `DISCORD_TOKEN` | – | Discord bot token (required) |

## Tests

```bash
pip install -r requirements.txt
pytest
```

All network/API calls are mocked in the tests, so no API key is needed.

## Roadmap

- [ ] Slash commands
- [ ] `!imagine` image generation via the Grok image API
- [ ] Per-server configuration file

## License

MIT © 2026 Lowe Malone
