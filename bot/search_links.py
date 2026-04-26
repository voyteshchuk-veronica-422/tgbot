import aiohttp
from dotenv import load_dotenv
import os
from typing import Any, Optional, Dict

load_dotenv()
API = os.getenv("API")
CX = os.getenv("CX")

async def fetch_search_results(query: str) -> Optional[Dict[str, Any]]:
    """Sends a request t othe Google Custom Search API to fetch search results"""
    url = f"https://www.googleapis.com/customsearch/v1?q={query}&key={API}&cx={CX}"
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            if response.status == 200:
                data = await response.json()
                return data
            else:
                print(f"Error: {response.status}")
                return None


async def search_movie(query: str) -> str:
    """Processes search results"""
    results = await fetch_search_results(query)
    data = ""
    if results and "items" in results:
        for i, item in enumerate(results["items"][:5]):
            data += f"{i + 1}. [{item['title']}]({item['link']})\n"
    else:
        data += "No results found."
    return data
