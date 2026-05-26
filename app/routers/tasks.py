from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.dependencies import get_current_user, get_storage
from app.schemas import TaskCreate, TaskOut, TaskStatusUpdate, User
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=TaskOut)
def create_task(
    data: TaskCreate,
    user: User = Depends(get_current_user),
    store: TaskStorage = Depends(get_storage),
) -> TaskOut:
    return store.add({**data.model_dump(), "owner_id": user.id})


@router.get("", response_model=list[TaskOut])
def list_tasks(
    status: str | None = None,
    min_priority: int | None = None,
    user: User = Depends(get_current_user),
    store: TaskStorage = Depends(get_storage),
) -> list[TaskOut]:
    return store.list_for_owner(user.id, status=status, min_priority=min_priority)


@router.get("/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    user: User = Depends(get_current_user),
    store: TaskStorage = Depends(get_storage),
) -> TaskOut:
    task = store.get(task_id)
    if task is None or task.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.patch("/{task_id}/status", response_model=TaskOut)
def update_status(
    task_id: int,
    data: TaskStatusUpdate,
    user: User = Depends(get_current_user),
    store: TaskStorage = Depends(get_storage),
) -> TaskOut:
    task = store.get(task_id)
    if task is None or task.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    task.status = data.status
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    user: User = Depends(get_current_user),
    store: TaskStorage = Depends(get_storage),
) -> Response:
    task = store.get(task_id)
    if task is None or task.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    store.delete(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
