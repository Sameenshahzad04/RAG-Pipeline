from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import documents_router
from database import Base,engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="RAG Document Pipeline")

# CORS for React
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8501",   
        "http://127.0.0.1:8501",   
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Include router
app.include_router(documents_router.document_routes)

@app.get("/health")
async def health():
    return {"status": "healthy"}



@app.get("/")
async def root():
    return {"message": "RAG Pipeline API", "docs": "/docs"}