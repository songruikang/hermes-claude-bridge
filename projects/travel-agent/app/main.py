from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.web.routes import router

app = FastAPI(title="Travel Agent MVP")
app.include_router(router)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
