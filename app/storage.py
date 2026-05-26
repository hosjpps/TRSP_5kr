from app.schemas import TaskOut


class TaskStorage:
    def __init__(self) -> None:
        self._tasks: dict[int, TaskOut] = {}
        self._next_id = 1

    def clear(self) -> None:
        self._tasks.clear()
        self._next_id = 1

    def add(self, data: dict) -> TaskOut:
        task = TaskOut(id=self._next_id, **data)
        self._tasks[task.id] = task
        self._next_id += 1
        return task

    def get(self, task_id: int) -> TaskOut | None:
        return self._tasks.get(task_id)

    def delete(self, task_id: int) -> bool:
        return self._tasks.pop(task_id, None) is not None

    def list_for_owner(
        self,
        owner_id: int,
        status: str | None = None,
        min_priority: int | None = None,
    ) -> list[TaskOut]:
        result = [t for t in self._tasks.values() if t.owner_id == owner_id]
        if status is not None:
            result = [t for t in result if t.status == status]
        if min_priority is not None:
            result = [t for t in result if t.priority >= min_priority]
        return result

    def all(self) -> list[TaskOut]:
        return list(self._tasks.values())


storage = TaskStorage()
