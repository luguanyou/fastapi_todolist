"""
Todo CRUD 操作
封装所有数据库操作逻辑
"""
from typing import Optional, Sequence
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.todo import Todo
from app.schemas.todo import TodoCreate, TodoUpdate


class CRUDTodo:
    """Todo CRUD 操作类"""
    
    async def create(
        self,
        db: AsyncSession,
        *,
        obj_in: TodoCreate
    ) -> Todo:
        """
        创建新的 Todo 任务
        
        Args:
            db: 数据库会话
            obj_in: 创建 Todo 的数据
            
        Returns:
            Todo: 创建的 Todo 对象
        """
        db_obj = Todo(
            title=obj_in.title,
            description=obj_in.description,
            completed=obj_in.completed,
            priority=obj_in.priority
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def get(
        self,
        db: AsyncSession,
        *,
        id: int
    ) -> Optional[Todo]:
        """
        根据 ID 获取单个 Todo
        
        Args:
            db: 数据库会话
            id: Todo ID
            
        Returns:
            Optional[Todo]: Todo 对象或 None
        """
        result = await db.execute(
            select(Todo).where(Todo.id == id)
        )
        return result.scalar_one_or_none()
    
    async def get_multi(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        completed: Optional[bool] = None,
        search: Optional[str] = None,
        priority: Optional[int] = None
    ) -> Sequence[Todo]:
        """
        获取 Todo 列表（支持过滤和分页）
        
        Args:
            db: 数据库会话
            skip: 跳过记录数
            limit: 返回记录数
            completed: 完成状态过滤
            search: 搜索关键词（标题或描述）
            priority: 优先级过滤
            
        Returns:
            Sequence[Todo]: Todo 列表
        """
        query = select(Todo).order_by(Todo.created_at.desc())
        
        # 应用过滤条件
        if completed is not None:
            query = query.where(Todo.completed == completed)
        
        if priority is not None:
            query = query.where(Todo.priority == priority)
        
        if search:
            search_pattern = f"%{search}%"
            query = query.where(
                or_(
                    Todo.title.like(search_pattern),
                    Todo.description.like(search_pattern)
                )
            )
        
        # 应用分页
        query = query.offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_count(
        self,
        db: AsyncSession,
        *,
        completed: Optional[bool] = None,
        search: Optional[str] = None,
        priority: Optional[int] = None
    ) -> int:
        """
        获取 Todo 总数（支持过滤）
        
        Args:
            db: 数据库会话
            completed: 完成状态过滤
            search: 搜索关键词
            priority: 优先级过滤
            
        Returns:
            int: Todo 总数
        """
        query = select(func.count(Todo.id))
        
        # 应用过滤条件
        if completed is not None:
            query = query.where(Todo.completed == completed)
        
        if priority is not None:
            query = query.where(Todo.priority == priority)
        
        if search:
            search_pattern = f"%{search}%"
            query = query.where(
                or_(
                    Todo.title.like(search_pattern),
                    Todo.description.like(search_pattern)
                )
            )
        
        result = await db.execute(query)
        return result.scalar_one()
    
    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: Todo,
        obj_in: TodoUpdate
    ) -> Todo:
        """
        更新 Todo
        
        Args:
            db: 数据库会话
            db_obj: 数据库中的 Todo 对象
            obj_in: 更新数据
            
        Returns:
            Todo: 更新后的 Todo 对象
        """
        update_data = obj_in.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def delete(
        self,
        db: AsyncSession,
        *,
        id: int
    ) -> Optional[Todo]:
        """
        删除 Todo
        
        Args:
            db: 数据库会话
            id: Todo ID
            
        Returns:
            Optional[Todo]: 被删除的 Todo 对象或 None
        """
        db_obj = await self.get(db, id=id)
        if db_obj:
            await db.delete(db_obj)
            await db.commit()
        return db_obj


# 创建全局 CRUD 实例
crud_todo = CRUDTodo()
