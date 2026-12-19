from fastapi import FastAPI

from app.api.v1.router import api_router

app = FastAPI(
    title="EduFin Assist API",
    description="AI-powered education and financial services automation platform.",
    version="1.0.0",
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Welcome to EduFin Assist API",
        "docs": "/docs",
    }