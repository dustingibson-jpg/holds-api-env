from datetime import datetime, timezone
from uuid import uuid4


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class InMemoryStore:
    def __init__(self) -> None:
        self.users_by_email: dict[str, dict] = {}
        self.users_by_id: dict[str, dict] = {}
        self.tokens: dict[str, str] = {}
        self.holds: dict[str, dict] = {}
        self.idempotency: dict[tuple[str, str], dict] = {}

    def new_id(self, prefix: str) -> str:
        return f"{prefix}_{uuid4().hex[:12]}"


store = InMemoryStore()
