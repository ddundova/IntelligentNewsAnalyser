from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.controllers.web import router as web_router
from app.database.init_db import init_db

app = FastAPI(
    title='AI Demo App',
    description="AI-powered news analysis platform",
    version="1.0.0"
)

templates = Jinja2Templates(directory="app/templates")
app.mount('/static', StaticFiles(directory='app/static'), name='static')

@app.on_event("startup")
def startup_event():
    init_db()

app.include_router(web_router)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "News Analyzer API"}