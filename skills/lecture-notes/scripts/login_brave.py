"""Sign in to iCampus by hand in a Brave window and keep the session for later syncs.

Run: uv run python login_brave.py
The window uses a fresh temporary profile, not your everyday Brave profile.
"""

import asyncio

from playwright.async_api import BrowserType

from icampus.browser import exclusive, open_session
from icampus.config import Settings
from icampus.probe import wait_manual_login
from icampus.store import Store

BRAVE = "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"

_launch = BrowserType.launch


async def _launch_brave(self, *args, **kwargs):
    return await _launch(self, *args, executable_path=BRAVE, **kwargs)


async def main() -> None:
    BrowserType.launch = _launch_brave
    settings = Settings()
    store = Store(settings.db_path)
    async with exclusive(settings.data_dir, 45) as held:
        if not held:
            raise SystemExit("A sync or download is running. Try again shortly.")
        async with open_session(settings, store, headless=False) as session:
            if await session.logged_in():
                print("Already signed in.")
            else:
                await wait_manual_login(session)
                print("Login session saved.")


if __name__ == "__main__":
    asyncio.run(main())
