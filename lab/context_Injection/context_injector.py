from livekit.agents import Agent


async def inject_context(agent: Agent, message: str):

    # 1. Copiar o contexto atual
    ctx = agent.chat_ctx.copy()

    # 2. Adicionar uma nova informação
    ctx.add_message(
        role="system",
        content=message
    )

    # 3. Atualizar o contexto do agente
    await agent.update_chat_ctx(ctx)

    # 4. Imprimir a informação injetada
    print(f"[CONTEXT] {message}", flush=True)