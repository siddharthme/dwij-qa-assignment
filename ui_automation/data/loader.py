"""Load test data from the JSON files in this folder."""

import json
from dataclasses import dataclass
from pathlib import Path

from ui_automation.config.settings import settings

DATA_DIR = Path(__file__).parent


@dataclass(frozen=True)
class LoginCase:
    case_id: str
    username: str
    password: str
    expected_error: str | None  # None means the login should succeed


def load_login_cases(file_name: str = "login_cases.json") -> list[LoginCase]:
    raw_cases = json.loads((DATA_DIR / file_name).read_text(encoding="utf-8"))
    return [
        LoginCase(
            case_id=case["case_id"],
            username=case["username"],
            # null in the file means "use the shared practice password from settings"
            password=case["password"] if case["password"] is not None else settings.password,
            expected_error=case["expected_error"],
        )
        for case in raw_cases
    ]
