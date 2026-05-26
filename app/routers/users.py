from fastapi import APIRouter, Depends

from app.dependencies import get_current_user
from app.schemas import User

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=User)
def read_me(user: User = Depends(get_current_user)) -> User:
    return user


@router.get("/{user_id}", response_model=User)
def read_user(user_id: int, user: User = Depends(get_current_user)) -> User:
    # demo storage has no user registry; echo role of requester for self, else "user"
    role = user.role if user_id == user.id else "user"
    return User(id=user_id, role=role)
