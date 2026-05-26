from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.dependencies import get_storage, require_admin
from app.schemas import AdminStats, User
from app.storage import TaskStorage

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStats)
def stats(
    _: User = Depends(require_admin),
    store: TaskStorage = Depends(get_storage),
) -> AdminStats:
    by_status = {"todo": 0, "in_progress": 0, "done": 0}
    for task in store.all():
        by_status[task.status] += 1
    return AdminStats(total_tasks=len(store.all()), by_status=by_status)


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_any_task(
    task_id: int,
    _: User = Depends(require_admin),
    store: TaskStorage = Depends(get_storage),
) -> Response:
    if not store.delete(task_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
