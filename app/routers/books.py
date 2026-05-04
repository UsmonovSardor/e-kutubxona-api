import json

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Book, User, Transaction
from app.schemas import BookResponse, BookCreate
from app.auth import get_current_user
from app.redis_client import redis_client

router = APIRouter(prefix="/books", tags=["Books"])


@router.get("/", response_model=list[BookResponse])
def get_books(
    genre: str | None = None,
    author: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Book)

    if genre:
        query = query.filter(Book.genre.ilike(f"%{genre}%"))

    if author:
        query = query.filter(Book.author.ilike(f"%{author}%"))

    offset = (page - 1) * limit
    return query.offset(offset).limit(limit).all()


@router.post("/", response_model=BookResponse)
def create_book(
    book_data: BookCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_book = Book(
        title=book_data.title,
        author=book_data.author,
        price=book_data.price,
        genre=book_data.genre,
        available_copies=book_data.available_copies
    )

    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    return new_book


@router.post("/buy/{book_id}")
def buy_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Kitob topilmadi")

    if book.available_copies <= 0:
        raise HTTPException(status_code=400, detail="Kitob mavjud emas")

    if current_user.balance < book.price:
        raise HTTPException(status_code=400, detail="Balans yetarli emas")

    current_user.balance -= book.price
    book.available_copies -= 1

    transaction = Transaction(
        user_id=current_user.id,
        book_id=book.id,
        type="buy"
    )

    db.add(transaction)
    db.commit()

    redis_client.delete(f"book:{book_id}")

    return {
        "message": "Kitob muvaffaqiyatli sotib olindi",
        "user_balance": current_user.balance,
        "book_available_copies": book.available_copies
    }


@router.get("/{book_id}", response_model=BookResponse)
def get_book_detail(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cache_key = f"book:{book_id}"
    cached_book = redis_client.get(cache_key)

    if cached_book:
        return json.loads(cached_book)

    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Kitob topilmadi")

    book_data = {
        "id": book.id,
        "title": book.title,
        "author": book.author,
        "price": book.price,
        "genre": book.genre,
        "available_copies": book.available_copies
    }

    redis_client.setex(cache_key, 60, json.dumps(book_data))

    return book_data