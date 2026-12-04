from dataclasses import dataclass


@dataclass
class UserData:
    name: str | None = None
    intent: str | None = None
    department: str | None = None