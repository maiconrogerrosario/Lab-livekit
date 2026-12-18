import asyncio
import os

from dotenv import load_dotenv
from livekit import api


load_dotenv()


async def main() -> None:

    livekit_url = os.getenv(
        "LIVEKIT_HTTP_URL", "http://localhost:7880"
    )

    api_key = os.environ["LIVEKIT_API_KEY"]
    api_secret = os.environ["LIVEKIT_API_SECRET"]

    lkapi = api.LiveKitAPI(
        url=livekit_url,
        api_key=api_key,
        api_secret=api_secret,
    )

    try:
        # Cria o outbound trunk para o Asterisk.
        trunk_request = api.CreateSIPOutboundTrunkRequest(
            trunk=api.SIPOutboundTrunkInfo(
                name="Asterisk Outbound",
                address=os.environ["ASTERISK_ADDRESS"],
                numbers=[os.environ["SIP_FROM_NUMBER"]],
            )
        )

        trunk = await lkapi.sip.create_outbound_trunk(
            trunk_request
        )

        print("Outbound trunk criado:")
        print(f"ID: {trunk.sip_trunk_id}")
        print(f"Nome: {trunk.name}")
        print(f"Endereço: {trunk.address}")
        print(f"Números: {list(trunk.numbers)}")

        print("\nConfiguração concluída.")

    finally:
        await lkapi.aclose()


if __name__ == "__main__":
    asyncio.run(main())