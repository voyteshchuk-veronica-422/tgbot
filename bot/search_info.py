import aiohttp
from dotenv import load_dotenv
import os
from typing import Any, List, Optional, Dict

load_dotenv()
API = os.getenv("KP")

async def fetch_search_results(query: str) -> Optional[Dict[str, Any]]:
    """Sends request to the Kinopoisk API to search for movies/series"""
    url = f"https://api.kinopoisk.dev/v1.4/movie/search"
    async with aiohttp.ClientSession() as session:
        async with session.get(url, params={"query":query}, headers={"X-API-KEY":API}) as response:
            if response.status == 200:
                data = await response.json()
                return data
            else:
                print(f"Error: {response.status}")
                return None


async def search_data(query: str) -> List[str]:
    """Processes search results"""
    result = await fetch_search_results(query)
    q = -1
    for i in range(len(result)):
        if result["docs"][i]["name"].lower() == query.lower():
            q = i
            break
    if q == -1:
        return []
    docs = result["docs"][q]
    name = docs["name"]
    year = docs["year"]
    is_series = docs["isSeries"]
    id = docs["id"]
    length = docs["movieLength"]
    description = docs["description"]
    poster = docs["poster"]["url"]
    rating_kp = docs["rating"]["kp"]
    rating_imdb = docs["rating"]["imdb"]
    genre = ", ".join([element["name"] for element in docs["genres"]])
    country = ", ".join([element["name"] for element in docs["countries"]])
    age_rating = docs["ageRating"]
    message1 = poster
    part1 = f"Название: {name}\nГод выхода: {year}\nЖанр: {genre}\nСтрана: {country}\nВозрастные ограничения: {age_rating}\n"
    part2 = f"Время (мин): {length}\nКинопоиск: {rating_kp}\nIMDb: {rating_imdb}\n"
    message2 = part1 + part2
    message3 = f"Описание:\n{description}"
    tpe = "series" if is_series else "film"
    message4 = f"[ССЫЛКА](https://www.ggpoisk.ru/{tpe}/{id}/)\nНе работает ссылка? Есть ещё!\n"
    return [message1, message2, message3, message4]