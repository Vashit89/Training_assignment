from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from auth import get_current_user
from models import User
from schemas import ReadingList, ReadingListCreate
from crud import create_reading_list_item, get_user_reading_list, update_reading_list_item, delete_reading_list_item

router = APIRouter()

@router.post("/", response_model=ReadingList)
def add_to_reading_list(
    item: ReadingListCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_reading_list_item(db=db, item=item, user_id=current_user.id)

@router.get("/", response_model=list[ReadingList])
def get_reading_list(
    status: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_user_reading_list(db=db, user_id=current_user.id, status=status)

@router.put("/{item_id}", response_model=ReadingList)
def update_reading_list_status(
    item_id: int,
    status: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verify ownership
    from models import ReadingList as ReadingListModel
    db_item = db.query(ReadingListModel).filter(ReadingListModel.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Reading list item not found")
    if db_item.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this item")
    return update_reading_list_item(db=db, item_id=item_id, status=status)

@router.delete("/{item_id}")
def remove_from_reading_list(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    from models import ReadingList as ReadingListModel
    db_item = db.query(ReadingListModel).filter(ReadingListModel.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Reading list item not found")
    if db_item.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this item")
    delete_reading_list_item(db=db, item_id=item_id)
    return {"message": "Item removed from reading list"}
