from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import auth, books

Base.metadata.create_all(bind=engine)

app = FastAPI(title="E-Kutubxona API")

origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "https://e-kutubxona-api-production.up.railway.app",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(books.router)


@app.get("/")
def root():
    return {"message": "E-Kutubxona API ishlayapti"}