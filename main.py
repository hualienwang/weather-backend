from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlmodel import Session, select
from contextlib import asynccontextmanager
from database import engine, create_db_and_tables
from models import WeatherQuery
import httpx
# import random
import os
from dotenv import load_dotenv

load_dotenv()

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
OPENWEATHER_URL = "http://api.openweathermap.org/data/2.5/weather"

# 生命週期：啟動時建立資料表
@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

app = FastAPI(lifespan=lifespan)

async def fetch_weather_from_api(city: str):
    params = {
        "q": city,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric",  # 攝氏
        "lang": "zh_tw"     # 中文描述（可選）
    }
    async with httpx.AsyncClient() as client:
        response = await client.get(OPENWEATHER_URL, params=params)
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="City not found")
        elif response.status_code != 200:
            raise HTTPException(status_code=500, detail="Weather API error")
        data = response.json()
        return {
            "city": data["name"],
            "temperature": round(data["main"]["temp"], 1),
            "description": data["weather"][0]["description"],
            "country": data["sys"]["country"]
        }
@app.get("/")
async def read_root():
    return {"message": "Welcome to the Weather API"}
@app.get("/weather/{city}")
async def get_weather(city: str):
    # 取得天氣
    weather = await fetch_weather_from_api(city)

    # 存入資料庫
    with Session(engine) as session:
        query = WeatherQuery(
            city=city,
            temperature=weather["temperature"],
            description=weather["description"]
        )
        session.add(query)
        session.commit()

    return weather

@app.get("/history")
async def get_history():
    with Session(engine) as session:
        queries = session.exec(select(WeatherQuery).order_by(WeatherQuery.timestamp.desc()).limit(10)).all()
        return queries
    
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")
