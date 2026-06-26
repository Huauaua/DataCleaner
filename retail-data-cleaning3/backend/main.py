"""
零售交易数据清洗系统 — FastAPI Application Entry Point

Start with: uvicorn main:app --host 127.0.0.1 --port 8000 --reload
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import init_db
from api.upload import router as upload_router
from api.data import router as data_router
from api.logs import router as logs_router
from api.stats import router as stats_router

# Create tables on startup
init_db()

app = FastAPI(
    title="零售数据清洗系统",
    description="Retail Transaction Data Cleaning API",
    version="1.0.0",
)

# CORS — allow frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(upload_router, prefix="/api")
app.include_router(data_router, prefix="/api")
app.include_router(logs_router, prefix="/api")
app.include_router(stats_router, prefix="/api")


@app.get("/")
def root():
    """Health check endpoint."""
    return {
        "message": "零售数据清洗系统 API",
        "docs": "/docs",
        "version": "1.0.0",
    }
