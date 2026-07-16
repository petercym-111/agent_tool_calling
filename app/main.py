from fastapi import FastAPI

from app.endpoint import router as tool


app = FastAPI(title="Tool Calling Demo",
    version="1.0.0",)

app.include_router(tool)