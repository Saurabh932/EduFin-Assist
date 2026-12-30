import asyncio

from app.core.config import settings
from app.services.vector_store import (
    close_qdrant_client,
    ensure_collection,
    get_qdrant_client,
)


async def main():
    print("Initializing Qdrant collection...")

    await ensure_collection()

    client = get_qdrant_client()

    collection = await client.get_collection(
        collection_name=settings.qdrant_collection_name
    )

    print("\nCollection details:")
    print("Name:", settings.qdrant_collection_name)
    print("Status:", collection.status)
    print("Points:", collection.points_count)
    print("Vectors:", collection.config.params.vectors)

    print("\nCollection initialization successful.")

    await close_qdrant_client()


if __name__ == "__main__":
    asyncio.run(main())