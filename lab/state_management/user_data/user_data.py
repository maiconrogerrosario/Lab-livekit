from dataclasses import dataclass


@dataclass
class UserData:
    name: str | None = None
    intent: str | None = None
    status: str = "initial"

    def summary(self) -> str:
        return (
            f"Name: {self.name}\n"
            f"Intent: {self.intent}\n"
            f"Status: {self.status}"
        )