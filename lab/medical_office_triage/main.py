import logging

from dotenv import load_dotenv

from livekit.agents import (
    JobContext,
    AgentServer,
    AgentSession,
    cli,
)

from user_data import UserData
from triage_agent import TriageAgent
from support_agent import SupportAgent
from billing_agent import BillingAgent


load_dotenv()

logger = logging.getLogger("medical-office-triage")
logger.setLevel(logging.INFO)

server = AgentServer()


@server.rtc_session()
async def entrypoint(ctx: JobContext):

    await ctx.connect()

    # Shared userdata
    userdata = UserData(ctx=ctx)

    # Initialize agents
    triage_agent = TriageAgent()
    support_agent = SupportAgent()
    billing_agent = BillingAgent()

    # Agent Registry
    userdata.personas.update({
        "triage": triage_agent,
        "support": support_agent,
        "billing": billing_agent
    })

    # Shared session
    session = AgentSession[UserData](
        userdata=userdata
    )

    # Start with the triage agent
    await session.start(
        agent=triage_agent,
        room=ctx.room
    )


if __name__ == "__main__":
    cli.run_app(server)