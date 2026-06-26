from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class Task(Base):
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    status = Column(String(50), default="pending")  # pending, processing, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id = Column(Integer, default=1)  # 简化处理，默认用户ID为1
    source_files = Column(JSON, nullable=True)  # 存储上传的源文件路径列表

    # 关系
    process_steps = relationship("ProcessStep", back_populates="task", cascade="all, delete-orphan")
    result_files = relationship("ResultFile", back_populates="task", cascade="all, delete-orphan")

class ProcessStep(Base):
    __tablename__ = "process_steps"
    
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    step_order = Column(Integer, nullable=False)
    step_type = Column(String(100), nullable=False)  # 清洗、去重、格式转换等
    config = Column(JSON, nullable=False)  # 步骤配置参数
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    task = relationship("Task", back_populates="process_steps")

class ResultFile(Base):
    __tablename__ = "result_files"
    
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(50), nullable=False)  # excel, csv, json
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    task = relationship("Task", back_populates="result_files")

class DataTemplate(Base):
    __tablename__ = "data_templates"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    template_config = Column(JSON, nullable=False)  # 模板配置
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id = Column(Integer, default=1)

class ProcessingLog(Base):
    __tablename__ = "processing_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    log_type = Column(String(50), nullable=False)  # info, warning, error
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    task = relationship("Task")

class DataComparison(Base):
    __tablename__ = "data_comparisons"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    file1_path = Column(String(500), nullable=False)
    file2_path = Column(String(500), nullable=False)
    comparison_result = Column(JSON, nullable=True)
    status = Column(String(50), default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id = Column(Integer, default=1)