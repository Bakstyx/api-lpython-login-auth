import os
from dotenv import load_dotenv
from fastapi import FastAPI, Request, Form, Depends, HTTPException
from datetime import datetime
from sqlalchemy import text
from src.initializator import db_proyect, logger, run_initializator
from src.users.users_service import router as users

app = FastAPI(title="Login Auth API", version="1.0.0")

#db and schema creation
run_initializator()

logger.info("API started")


# Include routers
app.include_router(users)




@app.get("/")
async def read_root():
    return {"message": "Welcome to the Login Auth API"}

@app.get("/info")
def get_environment_info():
    return {
        "environment": os.getenv("env", "Not Set"),
        "database": os.getenv("db_name", "Not Set"),
        "database_user": os.getenv("db_user", "Not Set"),
        "database_host": os.getenv("db_host", "Not Set"),
        "database_port": os.getenv("db_port", "Not Set"),
        "database_schema": os.getenv("db_schema", "Not Set"),
    }


@app.get("/health")
async def health_check():
    return {"status": "ok",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}


@app.get("/health/db")
def get_db_health():
    if db_proyect.get_engine().connect().execute(text("SELECT 1")):
        return {"status": "ok connection sync"}
    else:
        return {"status": "error", "message": "Database connection failed"}

@app.get("/health/db_async")
async def get_db_async_health():
    try:
        async_engine = db_proyect.get_async_engine()
        async with async_engine.connect() as conn:
            result = await conn.execute(text("SELECT 1"))
            if result.scalar() == 1:
                return {"status": "ok connection async"}
            else:
                return {"status": "error", "message": "Database connection failed"}
    except Exception as e:
        logger.error(f"Async DB health check error: {e}")
        return {"status": "error", "message": str(e)}
