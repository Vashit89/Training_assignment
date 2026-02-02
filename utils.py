from sqlalchemy.orm import Session
from models import Book, Review

def get_book_average_rating(db: Session, book_id: int):
    reviews = db.query(Review).filter(Review.book_id == book_id).all()
    if not reviews:
        return 0
    total_rating = sum(review.rating for review in reviews)
    return total_rating / len(reviews)

def get_top_rated_books(db: Session, limit: int = 10):
    books = db.query(Book).all()
    books_with_ratings = [
        (book, get_book_average_rating(db, book.id))
        for book in books
    ]
    return sorted(books_with_ratings, key=lambda x: x[1], reverse=True)[:limit]

def format_book_data(book, db: Session):
    return {
        "id": book.id,
        "title": book.title,
        "author": book.author,
        "isbn": book.isbn,
        "description": book.description,
        "publication_year": book.publication_year,
        "genre": book.genre,
        "cover_url": book.cover_url,
        "rating": get_book_average_rating(db, book.id),
        "review_count": len(book.reviews)
    }
