from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from .weaviate_client import WeaviateMCQClient
from weaviate.classes.query import Filter
from pydantic import BaseModel


weav = WeaviateMCQClient()

app = FastAPI(title="mcq search API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SearchPayload(BaseModel):
    query: str


@app.post("/search")
def search_mcq(payload: SearchPayload):
    results = weav.search(payload.query)
    return {
        "count": len(results),
        "results": results
    }


@app.get("/ping")
def read_root():
    return "pong"
