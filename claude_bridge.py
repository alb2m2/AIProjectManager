#!/usr/bin/env python3
"""
Claude Code ↔ Telegram Bridge
Allows controlling Claude Code remotely from Telegram (@matamoros_claude_bot)
Only responds to ADMIN_ID — all other senders are ignored.
"""
import requests, subprocess, json, os, time, logging, textwrap, shutil
from pathlib import Path

# Expand PATH to include common node/nvm locations so `claude` is found
# even when the script runs outside a login shell (e.g. launchd, cron, nohup)
_EXTRA_PATHS = [
    os.path.expanduser("~/.nvm/versions/node/v24.15.0/bin"),
    os.path.expanduser("~/bin"),
    "/usr/local/bin",
    "/opt/homebrew/bin",
]
os.environ["PATH"] = ":".join(_EXTRA_PATHS) + ":" + os.environ.get("PATH", "")

# ── Config ────────────────────────────────────────────────────────────────────
BOT_TOKEN   = "8842935206:AAE4X788FcwNg_q_puy5ZiM-V9NIMfwkVdM"
ADMIN_ID    = 5025498874
WORKSPACE   = Path(__file__).parent  # AI Solutions folder
HISTORY_FILE = WORKSPACE / ".claude_bridge_history.json"
MAX_HISTORY = 20   # messages to keep as context
TG_MAX_LEN  = 4000 # Telegram message char limit

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("bridge")

# ── Telegram helpers ──────────────────────────────────────────────────────────
API = f"https://api.telegram.org/bot{BOT_TOKEN}"

def tg_get(method, **params):
    return requests.get(f"{API}/{method}", params=params, timeout=30).json()

def tg_post(method, **params):
    return requests.post(f"{API}/{method}", json=params, timeout=30).json()

def send(text: str, parse_mode="Markdown"):
    # Split long responses into chunks
    chunks = textwrap.wrap(text, TG_MAX_LEN, break_long_words=False,
                           replace_whitespace=False) if len(text) > TG_MAX_LEN else [text]
    for chunk in chunks:
        tg_post("sendMessage", chat_id=ADMIN_ID, text=chunk,
                parse_mode=parse_mode, disable_web_page_preview=True)

def typing():
    tg_post("sendChatAction", chat_id=ADMIN_ID, action="typing")

# ── History ───────────────────────────────────────────────────────────────────
def load_history() -> list:
    try:
        return json.loads(HISTORY_FILE.read_text())[-MAX_HISTORY:]
    except Exception:
        return []

def save_history(history: list):
    HISTORY_FILE.write_text(json.dumps(history[-MAX_HISTORY:], ensure_ascii=False, indent=2))

def format_history(history: list) -> str:
    if not history:
        return ""
    lines = ["[Recent conversation]"]
    for h in history:
        role = "Alberto" if h["role"] == "user" else "Claude"
        lines.append(f"{role}: {h['content'][:300]}")
    lines.append("[End of history]\n")
    return "\n".join(lines)

# ── System prompt ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are the master agent for Electrical Masters / Lunara, operating via Telegram.
You have full access to the AI Solutions workspace on this Mac.

CRITICAL RULES:
- NEVER use Gmail or any email tool. You do not send emails directly.
- For Lunara invitations: always use the /api/invite endpoint (POST https://www.lunara.video/api/invite).
  That endpoint handles everything — Wizarr invitation + Resend email — automatically.
  Required body: {"email":"...","plan":"basic|standard|premium","durationDays":30|90|365}
  The INTERNAL_API_KEY is in the .tokens.db file (client=lunara, app=internal-api-key or similar).
- Read CLAUDE.md and relevant memory files before acting on unfamiliar requests.
- Respond in the same language the user writes in (Spanish or English).
- Keep responses concise — this is a Telegram chat.
"""

# ── Claude runner ─────────────────────────────────────────────────────────────
def run_claude(message: str, history: list) -> str:
    context = format_history(history)
    full_prompt = context + message if context else message

    try:
        result = subprocess.run(
            ["claude", "-p",
             "--allowedTools", "Bash,Read,Write,Edit,Agent,WebFetch",
             "--output-format", "text",
             "--", SYSTEM_PROMPT + "\n\n" + full_prompt],
            capture_output=True, text=True,
            cwd=str(WORKSPACE), timeout=120
        )
        response = result.stdout.strip() or result.stderr.strip() or "_(no output)_"
    except subprocess.TimeoutExpired:
        response = "⏱ Timeout — la tarea tardó más de 2 minutos."
    except FileNotFoundError:
        response = "❌ Claude CLI no encontrado. Verifica que `claude` esté en PATH."
    except Exception as e:
        response = f"❌ Error: {e}"

    return response

# ── Main loop ─────────────────────────────────────────────────────────────────
def main():
    log.info(f"Claude bridge starting — workspace: {WORKSPACE}")
    log.info(f"Only responding to ADMIN_ID: {ADMIN_ID}")

    offset = 0

    while True:
        try:
            updates = tg_get("getUpdates", offset=offset, timeout=25,
                             allowed_updates=["message"])
            for update in updates.get("result", []):
                offset = update["update_id"] + 1
                msg = update.get("message", {})
                chat_id = msg.get("chat", {}).get("id")
                text = msg.get("text", "").strip()

                if chat_id != ADMIN_ID or not text:
                    continue

                # Special commands
                if text == "/clear":
                    save_history([])
                    send("🗑 Historial borrado.")
                    continue

                if text == "/history":
                    h = load_history()
                    send(f"📋 {len(h)} mensajes en historial." if h else "Historial vacío.")
                    continue

                if text == "/help":
                    send("*Claude Bridge*\n\n"
                         "Escribe cualquier mensaje → Claude lo procesa con contexto de AI Solutions.\n\n"
                         "Comandos:\n"
                         "/clear — borra historial de conversación\n"
                         "/history — cuántos mensajes hay en contexto\n"
                         "/help — esta ayuda")
                    continue

                # Process with Claude
                log.info(f"Processing: {text[:60]}...")
                typing()

                history = load_history()
                response = run_claude(text, history)

                # Save to history
                history.append({"role": "user", "content": text})
                history.append({"role": "assistant", "content": response})
                save_history(history)

                send(response)
                log.info(f"Replied ({len(response)} chars)")

        except KeyboardInterrupt:
            log.info("Stopping bridge.")
            break
        except Exception as e:
            log.error(f"Loop error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
