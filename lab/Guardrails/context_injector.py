from livekit.agents import Agent


import logging


logger = logging.getLogger(__name__)


async def inject_context(session, context: str):

    agent = session.current_agent

    chat_ctx = agent.chat_ctx.copy()

    chat_ctx.add_message(
        role="system",
        content=context
    )

    await agent.update_chat_ctx(chat_ctx)

    logger.info("[CONTEXT INJECTOR] %s", context)