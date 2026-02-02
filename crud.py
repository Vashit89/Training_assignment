from sqlalchemy.orm import Session
from models import User, Book, Review, ReadingList
from schemas import UserCreate, BookCreate, ReviewCreate, ReadingListCreate
from auth import get_password_hash

# User CRUD
def create_user(db: Session, user: UserCreate):
    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=get_password_hash(user.password)
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()

# Book CRUD
def create_book(db: Session, book: BookCreate):
    db_book = Book(**book.dict())
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

def get_book(db: Session, book_id: int):
    return db.query(Book).filter(Book.id == book_id).first()

def get_books(db: Session, skip: int = 0, limit: int = 10):
    return db.query(Book).offset(skip).limit(limit).all()

def search_books(db: Session, query: str):
    return db.query(Book).filter(
        (Book.title.ilike(f"%{query}%")) |
        (Book.author.ilike(f"%{query}%"))
    ).all()

# Review CRUD
def create_review(db: Session, review: ReviewCreate, user_id: int):
    db_review = Review(
        book_id=review.book_id,
        user_id=user_id,
        rating=review.rating,
        title=review.title,
        content=review.content
    )
    db.add(db_review)
    db.commit()
    db.refresh(db_review)
    return db_review

def get_user_book_review(db: Session, user_id: int, book_id: int):
    """Check if user already has a review for this book"""
    return db.query(Review).filter(
        (Review.user_id == user_id) & (Review.book_id == book_id)
    ).first()

def get_review(db: Session, review_id: int):
    return db.query(Review).filter(Review.id == review_id).first()

def get_book_reviews(db: Session, book_id: int):
    return db.query(Review).filter(Review.book_id == book_id).all()

def update_review(db: Session, review_id: int, review: ReviewCreate):
    db_review = db.query(Review).filter(Review.id == review_id).first()
    if db_review:
        for key, value in review.dict().items():
            setattr(db_review, key, value)
        db.commit()
        db.refresh(db_review)
    return db_review

def delete_review(db: Session, review_id: int):
    db_review = db.query(Review).filter(Review.id == review_id).first()
    if db_review:
        db.delete(db_review)
        db.commit()
    return db_review

# Reading List CRUD
def create_reading_list_item(db: Session, item: ReadingListCreate, user_id: int):
    db_item = ReadingList(
        user_id=user_id,
        book_id=item.book_id,
        status=item.status
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

def get_user_reading_list(db: Session, user_id: int, status: str = None):
    query = db.query(ReadingList).filter(ReadingList.user_id == user_id)
    if status:
        query = query.filter(ReadingList.status == status)
    return query.all()

def update_reading_list_item(db: Session, item_id: int, status: str):
    db_item = db.query(ReadingList).filter(ReadingList.id == item_id).first()
    if db_item:
        db_item.status = status
        db.commit()
        db.refresh(db_item)
    return db_item

def delete_reading_list_item(db: Session, item_id: int):
    db_item = db.query(ReadingList).filter(ReadingList.id == item_id).first()
    if db_item:
        db.delete(db_item)
        db.commit()
    return db_item
