from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from schemas import Book, BookCreate
from crud import create_book, get_book, get_books, search_books
from utils import format_book_data

router = APIRouter()

@router.post("/", response_model=Book)
def create_new_book(book: BookCreate, db: Session = Depends(get_db)):
    return create_book(db=db, book=book)

@router.get("/", response_model=list[Book])
def list_books(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return get_books(db=db, skip=skip, limit=limit)

@router.get("/search", response_model=list[Book])
def search_book(query: str, db: Session = Depends(get_db)):
    return search_books(db=db, query=query)

@router.get("/{book_id}", response_model=Book)
def get_book_details(book_id: int, db: Session = Depends(get_db)):
    db_book = get_book(db=db, book_id=book_id)
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    return db_book
