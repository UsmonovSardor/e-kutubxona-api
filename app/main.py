from fastapi import FastAPI

from app.database import Base, engine
from app.routers import auth, books

Base.metadata.create_all(bind=engine)

app = FastAPI(title="E-Kutubxona API")


app.include_router(auth.router)
app.include_router(books.router)


@app.get("/")
def root():
    return {"message": "E-Kutubxona API ishlayapti"}