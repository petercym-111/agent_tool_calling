from fastapi import FastAPI

from app.api.chat_router import router


app = FastAPI(title="Tool Calling Agent")


app.include_router(router)