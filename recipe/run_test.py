"""A new reader must see rules written before it connected."""

import asyncio
import pickle

from docket import Docket


async def check_snapshot():
    async with Docket(url="memory://conda") as writer:
        async with writer.redis() as redis:
            await redis.xadd(
                writer.strike_list.strike_key,
                {
                    "direction": "snapshot",
                    "count": "1",
                    "0:parameter": "customer",
                    "0:operator": "==",
                    "0:value": pickle.dumps(7),
                },
            )

        async with Docket(url=writer.url) as reader:
            await asyncio.wait_for(reader.wait_for_strikes_loaded(), timeout=10)
            assert reader.strike_list.is_stricken({"customer": 7})
            assert not reader.strike_list.is_stricken({"customer": 8})


asyncio.run(check_snapshot())
