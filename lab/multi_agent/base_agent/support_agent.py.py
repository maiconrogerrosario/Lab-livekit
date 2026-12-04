from base_agent import BaseAgent


class SupportAgent(BaseAgent):

    def __init__(self, chat_ctx=None):
        super().__init__(
            chat_ctx=chat_ctx,
            instructions="""
            Você é um agente de suporte técnico.
            Utilize get_customer_data para consultar
            os dados do cliente.
            """
        )

    async def on_enter(self):

        self.session.userdata.department = "support"

        self.log_event("Suporte iniciado")

        await self.session.generate_reply(
            instructions="Inicie o atendimento técnico."
        )