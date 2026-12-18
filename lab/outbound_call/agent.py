import logging
import os

from dotenv import load_dotenv

from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    cli,
)

from livekit.plugins import openai


load_dotenv()


logging.basicConfig(level=logging.INFO)

logger = logging.getLogger("outbound-agent")


INSTRUCTIONS = """
Você é um assistente virtual de voz em português do Brasil.
Identifique-se como um assistente de inteligência artificial.
Informe que esta é uma ligação de teste.
Responda de forma curta, clara e natural.
Pare de falar quando o usuário interromper.
"""


class OutboundAgent(Agent):

    def __init__(self):
        super().__init__(
            instructions=INSTRUCTIONS
        )


server = AgentServer()


@server.rtc_session(agent_name="outbound-agent")
async def entrypoint(ctx: JobContext):

    logger.info("Job recebido: %s", ctx.room.name)

    await ctx.connect()

    try:

        # Aguarda o participante criado pelo make_call.py.
        participant = await ctx.wait_for_participant(
            identity="phone_user"
        )

        logger.info(
            "Participante SIP conectado: %s",
            participant.identity
        )

        # Configura a sessão do agente.
        session = AgentSession(
            llm=openai.realtime.RealtimeModel(
                model=os.getenv(
                    "OPENAI_REALTIME_MODEL",
                    "gpt-realtime-2"
                ),
                voice=os.getenv(
                    "OPENAI_REALTIME_VOICE",
                    "marin"
                ),
                modalities=["text", "audio"],
            )
        )

        # Inicia a sessão de conversação.
        await session.start(
            room=ctx.room,
            agent=OutboundAgent()
        )

        logger.info("Sessão do agente iniciada.")

    except Exception:

        logger.exception(
            "Erro ao iniciar a sessão do agente."
        )

        ctx.shutdown()


if __name__ == "__main__":
    cli.run_app(server)