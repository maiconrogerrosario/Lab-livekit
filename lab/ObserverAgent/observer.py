import asyncio

from livekit.agents.llm import ChatContext, ChatMessage


class ObserverAgent:

    def __init__(self, session, llm):
        self.session = session
        self.llm = llm

        self._setup_listeners()

    def _setup_listeners(self):

        @self.session.on("conversation_item_added")
        def on_message(event):

            item = event.item

            if isinstance(item, ChatMessage):

                if item.role == "user" and item.text_content:

                    asyncio.create_task(
                        self.analyze(item.text_content)
                    )

    async def analyze(self, text: str):

        ctx = ChatContext()

        ctx.add_message(
            role="system",
            content="Identifique a intenção do usuário."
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

        print(f"[OBSERVER] {response}", flush=True)