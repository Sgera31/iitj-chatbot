from duckduckgo_search import DDGS
import asyncio

class WebSearchTool:
    async def search(self, query: str):
        try:
            # We add 'site:iitjammu.ac.in' to prioritize official sources
            official_query = f"{query} site:iitjammu.ac.in"
            results = await asyncio.to_thread(self._run_search, official_query)
            return results
        except:
            return ""

    def _run_search(self, query: str):
        with DDGS() as ddgs:
            # Increase max_results to 7 to get more content
            raw = list(ddgs.text(query, max_results=7))
            return "\n".join([f"INFO: {r['body']}" for r in raw])