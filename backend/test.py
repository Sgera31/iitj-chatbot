from rag_engine import get_rag_engine
import asyncio

async def test():
    engine = get_rag_engine()
    # Test if the recursive search finds the fee structure
    context = engine.retrieve_context("B.Tech fee structure")
    print(f"Found {len(context)} chunks.")
    for c in context:
        print(f"--- Chunk ---\n{c[:200]}...")

asyncio.run(test())