import asyncio
import os

from dotenv import load_dotenv
from livekit import api

load_dotenv()


async def list_trunks():

    lkapi = api.LiveKitAPI(
        url=os.getenv("LIVEKIT_HTTP_URL", "http://localhost:7880"),
        api_key=os.environ["LIVEKIT_API_KEY"],
        api_secret=os.environ["LIVEKIT_API_SECRET"],
    )

    try:
        print("\n=== TRUNKS INBOUND ===")

        inbound = await lkapi.sip.list_sip_inbound_trunk(
            api.ListSIPInboundTrunkRequest()
        )

        print(inbound)

        print("\n=== TRUNKS OUTBOUND ===")

        outbound = await lkapi.sip.list_sip_outbound_trunk(
            api.ListSIPOutboundTrunkRequest()
        )

        print(outbound)

    finally:
        await lkapi.aclose()


if __name__ == "__main__":
    asyncio.run(list_trunks())