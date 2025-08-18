from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import ontology, endpoints
from app.core.query_compiler import router as query_router

app = FastAPI(
    title="NEXUS",
    description="Lightweight semantic layer and ontology manager",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ontology.router)
app.include_router(endpoints.router)
app.include_router(query_router)

@app.get("/")
def root():
    return {"message": "NEXUS API", "version": "0.1.0"}

@app.get("/health")
def health():
    return {"status": "healthy"}