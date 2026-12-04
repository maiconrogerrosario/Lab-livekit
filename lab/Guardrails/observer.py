import asyncio
import json
import logging

from livekit.agents.llm import ChatContext, ChatMessage

from guardrails import GUARDRAILS, OBSERVER_INSTRUCTIONS
from context_injector import inject_context


logger = logging.getLogger(__name__)


class ObserverAgent:

    def __init__(self, session, llm):

        self.session = session
        self.llm = llm

        self.lock = asyncio.Lock()
        self.applied_policies = set()

        self._setup_listeners()

    # ==========================================
    # MONITORAMENTO DA CONVERSA
    # ==========================================

    def _setup_listeners(self):

        @self.session.on("conversation_item_added")
        def on_message(event):

            item = event.item

            if isinstance(item, ChatMessage):

                if item.role == "user" and item.text_content:

                    asyncio.create_task(
                        self.analyze(item.text_content)
                    )

    # ==========================================
    # ANALISE COM O SEGUNDO LLM
    # ==========================================

    async def analyze(self, text: str):

        async with self.lock:

            try:

                ctx = ChatContext()

                ctx.add_message(
                    role="system",
                    content=OBSERVER_INSTRUCTIONS
                )

                ctx.add_message(
                    role="user",
                    content=text
                )

                response = ""

                async with self.llm.chat(chat_ctx=ctx) as stream:

                    async for chunk in stream:

                        if chunk.delta and chunk.delta.content:

                            response += chunk.delta.content

                logger.info("[OBSERVER] %s", response)

                # Converter resposta em JSON

                result = json.loads(response)

                # Aplicar guardrails

                await self.apply_guardrails(result)

            except Exception:

                logger.exception("[OBSERVER] Erro na análise")

    # ==========================================
    # APLICACAO DOS GUARDRAILS
    # ==========================================

    async def apply_guardrails(self, result):

        policies = result.get("policies", [])

        if not isinstance(policies, list):
            return

        for policy in policies:

            if not isinstance(policy, str):
                continue

            if policy not in GUARDRAILS:
                continue

            if policy in self.applied_policies:
                continue

            context = GUARDRAILS[policy]

            await inject_context(
                self.session,
                context
            )

            self.applied_policies.add(policy)

            logger.info(
                "[GUARDRAIL] Aplicado: %s", policy
            )