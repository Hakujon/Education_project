from fastapi import FastAPI
from app.rates.routes import router as rates_router

app = FastAPI()


@app.get("/")
async def root():
    return {
        "message": "Pong!"
    }

app.include_router(rates_router)
