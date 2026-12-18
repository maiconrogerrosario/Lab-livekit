from livekit.agents import JobContext
from livekit.agents.voice import Agent, RunContext


@dataclass
class UserData:
    """Stores data and agents to be shared across the session"""
    personas: dict[str, Agent] = field(default_factory=dict)
    prev_agent: Optional[Agent] = None
    ctx: Optional[JobContext] = None

    def summarize(self) -> str:
        return "User data: Medical office triage system"

RunContext_T = RunContext[UserData]

