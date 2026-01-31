"""
应用程序配置管理模块
使用 pydantic-settings 从环境变量加载配置
"""
from typing import Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用程序配置类"""
    
    # 应用程序配置
    APP_NAME: str = Field(default="FastAPI TodoList", description="应用程序名称")
    APP_VERSION: str = Field(default="1.0.0", description="应用程序版本")
    DEBUG: bool = Field(default=False, description="调试模式")
    
    # 数据库配置
    MYSQL_HOST: str = Field(default="localhost", description="MySQL 主机地址")
    MYSQL_PORT: int = Field(default=3306, description="MySQL 端口")
    MYSQL_USER: str = Field(default="root", description="MySQL 用户名")
    MYSQL_PASSWORD: str = Field(default="", description="MySQL 密码")
    MYSQL_DATABASE: str = Field(default="todolist", description="MySQL 数据库名")
    
    # 数据库连接池配置
    DB_POOL_SIZE: int = Field(default=5, description="数据库连接池大小")
    DB_MAX_OVERFLOW: int = Field(default=10, description="数据库连接池最大溢出")
    DB_POOL_RECYCLE: int = Field(default=3600, description="连接回收时间(秒)")
    DB_ECHO: bool = Field(default=False, description="是否打印 SQL 语句")
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )
    
    @property
    def database_url(self) -> str:
        """生成异步数据库连接 URL"""
        return (
            f"mysql+aiomysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
            f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}"
            f"?charset=utf8mb4"
        )
    
    @field_validator("MYSQL_PASSWORD", mode="before")
    @classmethod
    def validate_password(cls, v: Optional[str]) -> str:
        """验证密码不为空"""
        if v is None:
            return ""
        return v


# 创建全局配置实例
settings = Settings()
