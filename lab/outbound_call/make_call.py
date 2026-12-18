import argparse
import asyncio
import json
import logging
import os
import uuid

from dotenv import load_dotenv
from livekit import api

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("make-call")


async def make_call(phone_number: str) -> None:

    room_name = f"outbound-{uuid.uuid4().hex}"

    lkapi = api.LiveKitAPI(
        url=os.getenv("LIVEKIT_HTTP_URL", "http://localhost:7880"),
        api_key=os.environ["LIVEKIT_API_KEY"],
        api_secret=os.environ["LIVEKIT_API_SECRET"],
    )

    try:

        # Cria o dispatch do agente.
        dispatch = await lkapi.agent_dispatch.create_dispatch(
            api.CreateAgentDispatchRequest(
                agent_name="outbound-agent",
                room=room_name,
                metadata=json.dumps({
                    "phone_number": phone_number
                }),
            )
        )

        logger.info("Sala: %s", room_name)
        logger.info("Dispatch ID: %s", dispatch.id)

        # Origina a chamada SIP.
        logger.info("Discando para: %s", phone_number)

        participant = await lkapi.sip.create_sip_participant(
            api.CreateSIPParticipantRequest(
                sip_trunk_id="ST_DuF3QLE5uesH",
                sip_call_to=phone_number,
                room_name=room_name,
                participant_identity="phone_user",
                wait_until_answered=True,
            ),
            timeout=60,
        )

        logger.info("Ligação estabelecida.")
        logger.info("Participante: %s", participant)

    except Exception:
        logger.exception("Erro ao realizar chamada.")
        raise

    finally:
        await lkapi.aclose()


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "phone_number",
        help="Ramal de destino"
    )

    args = parser.parse_args()

    asyncio.run(make_call(args.phone_number))