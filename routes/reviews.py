from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from auth import get_current_user
from models import User
from schemas import Review, ReviewCreate
from crud import create_review, get_review, get_book_reviews, update_review, delete_review, get_book, get_user_book_review

router = APIRouter()

@router.post("/", response_model=Review)
def create_new_review(
    review: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verify book exists
    db_book = get_book(db=db, book_id=review.book_id)
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    # Check if user already has a review for this book
    existing_review = get_user_book_review(db=db, user_id=current_user.id, book_id=review.book_id)
    if existing_review:
        raise HTTPException(status_code=400, detail="You have already reviewed this book")
    
    return create_review(db=db, review=review, user_id=current_user.id)

@router.get("/{review_id}", response_model=Review)
def get_review_details(review_id: int, db: Session = Depends(get_db)):
    db_review = get_review(db=db, review_id=review_id)
    if not db_review:
        raise HTTPException(status_code=404, detail="Review not found")
    return db_review

@router.get("/book/{book_id}", response_model=list[Review])
def get_book_review_list(book_id: int, db: Session = Depends(get_db)):
    return get_book_reviews(db=db, book_id=book_id)

@router.put("/{review_id}", response_model=Review)
def update_review_details(
    review_id: int,
    review: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_review = get_review(db=db, review_id=review_id)
    if not db_review:
        raise HTTPException(status_code=404, detail="Review not found")
    if db_review.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this review")
    return update_review(db=db, review_id=review_id, review=review)

@router.delete("/{review_id}")
def delete_review_details(
    review_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_review = get_review(db=db, review_id=review_id)
    if not db_review:
        raise HTTPException(status_code=404, detail="Review not found")
    if db_review.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this review")
    delete_review(db=db, review_id=review_id)
    return {"message": "Review deleted successfully"}
