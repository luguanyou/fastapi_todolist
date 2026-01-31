"""
Todo API 路由端点
定义所有 Todo 相关的 API 接口
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.crud.crud_todo import crud_todo
from app.schemas.todo import (
    TodoCreate,
    TodoUpdate,
    TodoResponse,
    TodoListResponse
)


router = APIRouter()


@router.post(
    "/",
    response_model=TodoResponse,
    status_code=status.HTTP_201_CREATED,
    summary="创建新任务",
    description="创建一个新的 Todo 任务"
)
async def create_todo(
    *,
    db: AsyncSession = Depends(get_db),
    todo_in: TodoCreate
) -> TodoResponse:
    """
    创建新的 Todo 任务
    
    Args:
        db: 数据库会话
        todo_in: Todo 创建数据
        
    Returns:
        TodoResponse: 创建的 Todo 对象
    """
    todo = await crud_todo.create(db, obj_in=todo_in)
    return TodoResponse.model_validate(todo)


@router.get(
    "/",
    response_model=TodoListResponse,
    summary="获取任务列表",
    description="获取 Todo 任务列表，支持分页、搜索和过滤"
)
async def get_todos(
    *,
    db: AsyncSession = Depends(get_db),
    skip: int = Query(default=0, ge=0, description="跳过的记录数"),
    limit: int = Query(default=20, ge=1, le=100, description="返回的记录数"),
    completed: Optional[bool] = Query(default=None, description="过滤完成状态"),
    priority: Optional[int] = Query(default=None, ge=1, le=5, description="过滤优先级"),
    search: Optional[str] = Query(default=None, description="搜索关键词")
) -> TodoListResponse:
    """
    获取 Todo 列表
    
    Args:
        db: 数据库会话
        skip: 跳过记录数
        limit: 返回记录数
        completed: 完成状态过滤
        priority: 优先级过滤
        search: 搜索关键词
        
    Returns:
        TodoListResponse: Todo 列表和总数
    """
    # 获取总数
    total = await crud_todo.get_count(
        db,
        completed=completed,
        priority=priority,
        search=search
    )
    
    # 获取列表
    todos = await crud_todo.get_multi(
        db,
        skip=skip,
        limit=limit,
        completed=completed,
        priority=priority,
        search=search
    )
    
    return TodoListResponse(
        total=total,
        items=[TodoResponse.model_validate(todo) for todo in todos]
    )


@router.get(
    "/{todo_id}",
    response_model=TodoResponse,
    summary="获取单个任务",
    description="根据 ID 获取单个 Todo 任务"
)
async def get_todo(
    *,
    db: AsyncSession = Depends(get_db),
    todo_id: int
) -> TodoResponse:
    """
    根据 ID 获取单个 Todo
    
    Args:
        db: 数据库会话
        todo_id: Todo ID
        
    Returns:
        TodoResponse: Todo 对象
        
    Raises:
        HTTPException: 当 Todo 不存在时
    """
    todo = await crud_todo.get(db, id=todo_id)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with id {todo_id} not found"
        )
    return TodoResponse.model_validate(todo)


@router.put(
    "/{todo_id}",
    response_model=TodoResponse,
    summary="更新任务",
    description="更新指定 ID 的 Todo 任务"
)
async def update_todo(
    *,
    db: AsyncSession = Depends(get_db),
    todo_id: int,
    todo_in: TodoUpdate
) -> TodoResponse:
    """
    更新 Todo
    
    Args:
        db: 数据库会话
        todo_id: Todo ID
        todo_in: 更新数据
        
    Returns:
        TodoResponse: 更新后的 Todo 对象
        
    Raises:
        HTTPException: 当 Todo 不存在时
    """
    todo = await crud_todo.get(db, id=todo_id)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with id {todo_id} not found"
        )
    
    todo = await crud_todo.update(db, db_obj=todo, obj_in=todo_in)
    return TodoResponse.model_validate(todo)


@router.delete(
    "/{todo_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="删除任务",
    description="删除指定 ID 的 Todo 任务"
)
async def delete_todo(
    *,
    db: AsyncSession = Depends(get_db),
    todo_id: int
) -> None:
    """
    删除 Todo
    
    Args:
        db: 数据库会话
        todo_id: Todo ID
        
    Raises:
        HTTPException: 当 Todo 不存在时
    """
    todo = await crud_todo.delete(db, id=todo_id)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with id {todo_id} not found"
        )
