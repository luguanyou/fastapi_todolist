"""
Todo Pydantic 模型
定义请求和响应的数据验证模型
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class TodoBase(BaseModel):
    """Todo 基础模型"""
    
    title: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="任务标题",
        examples=["完成项目文档"]
    )
    description: Optional[str] = Field(
        None,
        description="任务描述",
        examples=["编写完整的 API 文档和使用说明"]
    )
    completed: bool = Field(
        default=False,
        description="是否完成"
    )
    priority: int = Field(
        default=1,
        ge=1,
        le=5,
        description="优先级(1-5，5最高)"
    )


class TodoCreate(TodoBase):
    """创建 Todo 的请求模型"""
    pass


class TodoUpdate(BaseModel):
    """更新 Todo 的请求模型 (所有字段可选)"""
    
    title: Optional[str] = Field(
        None,
        min_length=1,
        max_length=200,
        description="任务标题"
    )
    description: Optional[str] = Field(
        None,
        description="任务描述"
    )
    completed: Optional[bool] = Field(
        None,
        description="是否完成"
    )
    priority: Optional[int] = Field(
        None,
        ge=1,
        le=5,
        description="优先级(1-5)"
    )


class TodoInDB(TodoBase):
    """数据库中的 Todo 模型"""
    
    id: int = Field(..., description="任务ID")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")
    
    model_config = ConfigDict(from_attributes=True)


class TodoResponse(TodoInDB):
    """Todo 响应模型"""
    pass


class TodoListResponse(BaseModel):
    """Todo 列表响应模型"""
    
    total: int = Field(..., description="总数量")
    items: list[TodoResponse] = Field(..., description="Todo 列表")
    
    model_config = ConfigDict(from_attributes=True)
