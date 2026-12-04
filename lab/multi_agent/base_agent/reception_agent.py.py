from base_agent import BaseAgent


class ReceptionAgent(BaseAgent):

    def __init__(self):
        super().__init__(
            instructions="""
            Você é um agente de recepção.
            Pergunte o nome do cliente.
            Utilize identify_customer para salvar o nome.
            """
        )

    async def on_enter(self):

        self.session.userdata.department = "reception"

        self.log_event("Recepção iniciada")

        await self.session.generate_reply(
            instructions="Cumprimente o cliente."
        )