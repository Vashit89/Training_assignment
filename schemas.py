from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    username: str
    email: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class BookBase(BaseModel):
    title: str
    author: str
    isbn: str
    description: Optional[str] = None
    publication_year: Optional[int] = None
    genre: Optional[str] = None
    cover_url: Optional[str] = None

class BookCreate(BookBase):
    pass

class Book(BookBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class ReviewBase(BaseModel):
    rating: float
    title: str
    content: str

class ReviewCreate(ReviewBase):
    book_id: int

class Review(ReviewBase):
    id: int
    book_id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ReadingListBase(BaseModel):
    status: str  # want_to_read, reading, completed

class ReadingListCreate(BaseModel):
    book_id: int
    status: str

class ReadingList(ReadingListBase):
    id: int
    user_id: int
    book_id: int
    added_at: datetime

    class Config:
        from_attributes = True
