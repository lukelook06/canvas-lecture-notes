#!/usr/bin/env python3
"""Write skku-icampus-mcp/.env with fresh local tokens. No password is stored; sign in with login_brave.py."""
import os
import re
import secrets
import sys
from pathlib import Path

home = Path(os.environ.get("ICAMPUS_HOME", "~/skku-icampus-mcp")).expanduser()
example, env = home / ".env.example", home / ".env"
if env.exists():
    sys.exit(f"{env} already exists; left unchanged")
if not example.exists():
    sys.exit(f"{example} not found; clone cwon-z/skku-icampus-mcp first")
mcp, admin = secrets.token_hex(24), secrets.token_hex(24)
text = example.read_text(encoding="utf-8")
for name, value in {"ICAMPUS_API_TOKENS": f"mcp:{mcp},admin:{admin}", "ICAMPUS_MCP_API_TOKEN": mcp,
                    "ICAMPUS_MCP_TOKENS": ""}.items():
    text, count = re.subn(rf"^{name}=.*$", f"{name}={value}", text, flags=re.M)
    if not count:
        text += f"\n{name}={value}\n"
text += "\nICAMPUS_SYNC_TIMES=\n"  # no automatic sync
with open(env, "w", encoding="utf-8", opener=lambda p, f: os.open(p, f, 0o600)) as out:
    out.write(text)
print(f"wrote {env}")
