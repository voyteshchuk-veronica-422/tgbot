import os
import asyncio
from dotenv import load_dotenv

from search_links import search_movie
from search_info import search_data

from sqlalchemy import func
from db.database import get_db
from db.schema import Movie, SearchHistory

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message, URLInputFile

load_dotenv()
bot = Bot(token=os.getenv("TOKEN"))

dp = Dispatcher()

@dp.message(Command("start"))
async def start_handler(message: Message) -> None:
    """Welcome message"""
    await message.answer("Привет! Я бот для поиска фильмов и сериалов. Введи свой запрос!")


@dp.message(Command("help"))
async def help_handler(message: Message) -> None:
    """Provides help"""
    await message.answer("Нужна помощь? Сейчас всё объясню!\nДля поиска нужного фильма или сериала просто отправь мне его название\nС помощью команды /history можно посмотреть историю запросов, а /stats покажет статистику!")

@dp.message(Command("history"))
async def history_handler(message: Message) -> None:
    """Shows history"""
    db = next(get_db())
    history = (
        db.query(SearchHistory, Movie)
        .join(Movie, SearchHistory.movie_id == Movie.movie_id)
        .filter(SearchHistory.user_id == message.from_user.id)
        .order_by(SearchHistory.searched_at.desc())
        .limit(10)
        .all()
    )
    if not history:
        await message.answer("Запросов пока не было")
        return
    await message.answer("История поиска:\n" + "\n".join([f"{row[0].searched_at}: {row[1].title}" for row in history]))


@dp.message(Command("stats"))
async def stats_handler(message: Message) -> None:
    """Shows statistics"""
    db = next(get_db())
    stats = (
        db.query(Movie.title, func.count(SearchHistory.history_id))
        .join(SearchHistory, Movie.movie_id == SearchHistory.movie_id)
        .filter(SearchHistory.user_id == message.from_user.id)
        .group_by(Movie.title)
        .order_by(func.count(SearchHistory.history_id).desc())
        .all()
    )
    if not stats:
        await message.answer("Запросов не было")
        return
    await message.answer("Статистика фильмов:\n" + "\n".join([f"{row[0]}: {row[1]} раз(а)" for row in stats]))


@dp.message()
async def handle_message(message: Message) -> None:
    """Searching for films/series"""
    query = message.text.replace("Venom", "веном").replace("venom", "веном")
    await message.answer("Ищу фильм...")
    db = next(get_db())
    movie = db.query(Movie).filter(func.lower(Movie.title) == query.lower()).first()
    if not movie:
        query_google = query + "смотреть онлайн бесплатно полностью в хорошем качестве"
        results = await search_data(query)
        if results == []:
            await message.answer("Ничего не найдено")
            return
        data = await search_movie(query_google)
        movie = Movie(title=query, poster_url=results[0], basic_info=results[1], description=results[2], links=results[3] + data)
        db.add(movie)
        db.commit()
        db.refresh(movie)
    search = SearchHistory(user_id=message.from_user.id, movie_id=movie.movie_id)
    db.add(search)
    db.commit()
    image = URLInputFile(movie.poster_url, filename="image.jpg")
    await bot.send_photo(chat_id=message.chat.id, photo=image)
    await message.answer(movie.basic_info, parse_mode="Markdown")
    await message.answer(movie.description, parse_mode="Markdown")
    await message.answer(movie.links, parse_mode="Markdown", disable_web_page_preview=True)
    

async def main() -> None:
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())