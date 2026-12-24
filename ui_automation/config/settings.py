"""Run settings for the UI tests.

Every value comes from an environment variable with a sensible default, so the
tests never contain a URL, a browser name or a password.
"""

import os
from dataclasses import dataclass

SUPPORTED_BROWSERS = ("chromium", "firefox", "webkit")


@dataclass(frozen=True)
class Settings:
    base_url: str
    browser: str
    headless: bool
    timeout_ms: int
    slow_user_timeout_ms: int
    password: str

    @classmethod
    def from_env(cls) -> "Settings":
        browser = os.getenv("BROWSER", "chromium").lower()
        if browser not in SUPPORTED_BROWSERS:
            raise ValueError(
                f"BROWSER={browser!r} is not supported; use one of {SUPPORTED_BROWSERS}"
            )
        return cls(
            base_url=os.getenv("BASE_URL", "https://www.saucedemo.com").rstrip("/"),
            browser=browser,
            headless=os.getenv("HEADLESS", "true").lower() != "false",
            timeout_ms=int(os.getenv("TIMEOUT_MS", "10000")),
            slow_user_timeout_ms=int(os.getenv("SLOW_USER_TIMEOUT_MS", "20000")),
            # Public practice password shown on the Sauce Demo login page.
            password=os.getenv("SAUCE_PASSWORD", "secret_sauce"),
        )


settings = Settings.from_env()
