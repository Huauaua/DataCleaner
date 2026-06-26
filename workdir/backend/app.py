from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import os
from database import Base, engine

# 导入模型
from models import Task, ProcessStep, ResultFile, DataTemplate, ProcessingLog, DataComparison

# 创建数据库表
Base.metadata.create_all(bind=engine)

# 数据库迁移：为新版本添加 source_files 列（如列已存在则跳过）
from sqlalchemy import text, inspect
with engine.connect() as conn:
    inspector = inspect(conn)
    columns = [c['name'] for c in inspector.get_columns('tasks')]
    if 'source_files' not in columns:
        conn.execute(text("ALTER TABLE tasks ADD COLUMN source_files JSON"))
        conn.commit()

# 创建FastAPI应用
app = FastAPI(title="批量数据处理与可视化分析平台")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境中应该设置具体的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件目录
app.mount("/static", StaticFiles(directory="static"), name="static")

# 导入路由并注册
from routes import router
app.include_router(router, prefix="/api")

if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)