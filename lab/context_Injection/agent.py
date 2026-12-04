
import logging
import os

from dotenv import load_dotenv

from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    function_tool,
    cli,
    UserInputTranscribedEvent,
    ConversationItemAddedEvent,
)

from livekit.agents.llm import ChatMessage
from livekit.plugins import openai

from context_injector import inject_context


load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger("livekit-agent")


INSTRUCTIONS = """
Você é um assistente de voz em português do Brasil.
Responda de forma curta, clara e natural.
Pare de falar quando o usuário interromper.

Quando o usuário solicitar a ativação do contexto de teste,
execute a ferramenta activate_context.

Não invente informações.
"""


class Assistant(Agent):

    def __init__(self):
        super().__init__(instructions=INSTRUCTIONS)

    # =========================================================
    # INJEÇÃO DE CONTEXTO
    # =========================================================

    @function_tool()
    async def activate_context(self):
        """Ativa o contexto de teste."""

        await inject_context(
            agent=self,
            message=(
                "O cliente possui um desconto de 30%. "
                "O código promocional é SWITCH987."
            ),
        )

        return "Contexto atualizado com sucesso."


server = AgentServer()


@server.rtc_session()
async def entrypoint(ctx: JobContext):

    logger.info(
        "Job recebido para a sala: %s",
        ctx.room.name,
    )

    await ctx.connect()

    session = AgentSession(
        llm=openai.realtime.RealtimeModel(
            model=os.getenv(
                "OPENAI_REALTIME_MODEL",
                "gpt-realtime-2",
            ),
            voice=os.getenv(
                "OPENAI_REALTIME_VOICE",
                "marin",
            ),
            modalities=["text", "audio"],
        )
    )

    # =========================================================
    # TRANSCRIÇÃO DO USUÁRIO
    # =========================================================

    @session.on("user_input_transcribed")
    def on_user_input_transcribed(
        event: UserInputTranscribedEvent
    ):

        if event.is_final:
            print(
                f"\n👤 USUÁRIO: {event.transcript}",
                flush=True,
            )

    # =========================================================
    # MENSAGENS DA CONVERSA
    # =========================================================

    @session.on("conversation_item_added")
    def on_conversation_item_added(
        event: ConversationItemAddedEvent
    ):

        item = event.item

        if not isinstance(item, ChatMessage):
            return

        if item.role == "assistant":
            print(
                f"\n🤖 AGENTE: {item.text_content}",
                flush=True,
            )

    await session.start(
        room=ctx.room,
        agent=Assistant(),
    )

    await session.generate_reply(
        instructions=(
            "Cumprimente o usuário brevemente em português "
            "e pergunte como pode ajudá-lo."
        )
    )


if __name__ == "__main__":
    cli.run_app(server)
