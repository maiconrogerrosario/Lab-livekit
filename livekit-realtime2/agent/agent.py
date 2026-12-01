import logging
import os

from dotenv import load_dotenv
from livekit.agents import Agent, AgentServer, AgentSession, JobContext, cli
from livekit.plugins import openai

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("realtime2-agent")

INSTRUCTIONS = """
Você é um assistente de voz em português do Brasil.

Regras:
- Fale sempre em português do Brasil.
- Responda de maneira curta, clara e natural.
- Não use markdown na fala.
- Pare de falar quando o usuário interromper.
- Caso não compreenda, peça para o usuário repetir.
"""


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(instructions=INSTRUCTIONS)


server = AgentServer()


@server.rtc_session()
async def entrypoint(ctx: JobContext) -> None:
    logger.info("Job recebido para a sala: %s", ctx.room.name)

    await ctx.connect()

    model_name = os.getenv("OPENAI_REALTIME_MODEL", "gpt-realtime-2")
    voice = os.getenv("OPENAI_REALTIME_VOICE", "marin")

    session = AgentSession(
        llm=openai.realtime.RealtimeModel(
            model=model_name,
            voice=voice,
            modalities=["text", "audio"],
        )
    )

    await session.start(
        room=ctx.room,
        agent=Assistant(),
    )

    await session.generate_reply(
        instructions=(
            "Cumprimente o usuário brevemente em português do Brasil "
            "e pergunte como pode ajudá-lo."
        )
    )


if __name__ == "__main__":
    cli.run_app(server)
