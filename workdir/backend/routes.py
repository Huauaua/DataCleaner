from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Query, Body
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from database import get_db
import os
import pandas as pd
from datetime import datetime
import json
from models import Task, ProcessStep, ResultFile, DataTemplate, ProcessingLog, DataComparison
import shutil
import uuid

router = APIRouter()

# 1. 文件上传接口（支持多文件）
@router.post("/upload/")
async def upload_file(files: list[UploadFile] = File(...), db: Session = Depends(get_db)):
    # 创建上传目录
    upload_dir = "static/uploads"
    os.makedirs(upload_dir, exist_ok=True)

    uploaded_files = []
    for file in files:
        # 生成唯一文件名
        file_ext = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_ext}"
        file_path = os.path.join(upload_dir, unique_filename)

        # 保存文件
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        uploaded_files.append({
            "filename": file.filename,
            "file_path": file_path
        })

    # 创建任务，同时保存源文件路径
    task = Task(
        name=f"处理文件: {', '.join([f.filename for f in files])}",
        description=f"上传文件: {', '.join([f.filename for f in files])}",
        status="pending",
        source_files=[f["file_path"] for f in uploaded_files]
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    return {
        "task_id": task.id,
        "files": uploaded_files,
        "message": f"成功上传 {len(files)} 个文件"
    }

# 2. 数据处理接口
@router.post("/process/{task_id}")
async def process_data(task_id: int, request: dict = Body(default={}), db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    process_steps = request.get("steps", [])

    # 更新任务状态
    task.status = "processing"
    db.commit()

    try:
        # 从任务记录中获取上传的文件路径
        df = None
        source_files = task.source_files or []

        if source_files:
            for file_path in source_files:
                if not os.path.exists(file_path):
                    continue
                file_ext = os.path.splitext(file_path)[1].lower()
                try:
                    if file_ext in ['.xlsx', '.xls']:
                        temp_df = pd.read_excel(file_path)
                    elif file_ext == '.csv':
                        temp_df = pd.read_csv(file_path)
                    elif file_ext == '.txt':
                        temp_df = pd.read_csv(file_path, sep='\t')
                    else:
                        continue
                    # 合并多个文件
                    if df is None:
                        df = temp_df
                    else:
                        df = pd.concat([df, temp_df], ignore_index=True)
                except Exception as read_err:
                    # 记录读取错误但继续处理其他文件
                    error_log = ProcessingLog(
                        task_id=task_id,
                        log_type="error",
                        message=f"读取文件 {file_path} 失败: {str(read_err)}"
                    )
                    db.add(error_log)
                    continue

        if df is None:
            raise HTTPException(status_code=400, detail="没有可处理的文件数据")

        # 记录处理日志
        log_entry = ProcessingLog(
            task_id=task_id,
            log_type="info",
            message=f"开始处理，共 {len(df)} 行 {len(df.columns)} 列"
        )
        db.add(log_entry)

        # 执行处理步骤
        for step in process_steps:
            step_type = step.get("step_type")
            config = step.get("config", {})

            if step_type == "clean":
                rules = config.get("rules", [])
                if "去除空值" in rules:
                    df = df.dropna()
                if "去除空格" in rules:
                    for col in df.select_dtypes(include=['object']).columns:
                        df[col] = df[col].map(lambda x: x.strip() if isinstance(x, str) else x)
            elif step_type == "deduplicate":
                method = config.get("method", "完全重复行")
                if method == "完全重复行":
                    df = df.drop_duplicates()
                else:
                    fields = config.get("fields", [])
                    if fields:
                        # 只使用实际存在的字段
                        valid_fields = [f for f in fields if f in df.columns]
                        if valid_fields:
                            df = df.drop_duplicates(subset=valid_fields)
            elif step_type == "filter":
                condition = config.get("condition", "")
                if condition:
                    try:
                        df = df.query(condition)
                    except Exception:
                        pass  # 复杂条件可能无法通过query执行，跳过
            elif step_type == "sort":
                field = config.get("field")
                order = config.get("order", "asc")
                if field and field in df.columns:
                    df = df.sort_values(by=field, ascending=(order == "asc"))

        # 创建结果目录
        result_dir = "static/results"
        os.makedirs(result_dir, exist_ok=True)

        result_filename = f"result_{task_id}.csv"
        result_path = os.path.join(result_dir, result_filename)

        # 保存结果文件
        df.to_csv(result_path, index=False)

        # 保存结果文件记录
        result_file = ResultFile(
            task_id=task_id,
            filename=result_filename,
            file_path=result_path,
            file_type="csv"
        )
        db.add(result_file)

        # 保存处理步骤
        for i, step in enumerate(process_steps):
            process_step = ProcessStep(
                task_id=task_id,
                step_order=i+1,
                step_type=step.get("step_type"),
                config=step.get("config", {})
            )
            db.add(process_step)

        # 记录完成日志
        log_entry = ProcessingLog(
            task_id=task_id,
            log_type="info",
            message=f"处理完成，结果: {len(df)} 行 {len(df.columns)} 列"
        )
        db.add(log_entry)

        # 更新任务状态
        task.status = "completed"
        db.commit()
        db.refresh(result_file)

        return {
            "task_id": task_id,
            "status": "completed",
            "resultFiles": [{
                "id": result_file.id,
                "filename": result_filename,
                "file_path": result_path,
                "fileType": "csv"
            }]
        }
    except HTTPException:
        raise
    except Exception as e:
        # 更新任务状态为失败
        task.status = "failed"
        error_log = ProcessingLog(
            task_id=task_id,
            log_type="error",
            message=f"处理失败: {str(e)}"
        )
        db.add(error_log)
        db.commit()
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)}")

# 3. 获取任务列表（支持搜索、筛选、排序）
@router.get("/tasks/")
async def get_tasks(
    skip: int = 0,
    limit: int = 10,
    search: str = None,
    status: str = None,
    sort_by: str = None,
    sort_order: str = "desc",
    db: Session = Depends(get_db)
):
    query = db.query(Task)

    # 搜索功能
    if search:
        query = query.filter(
            (Task.name.contains(search)) | (Task.description.contains(search))
        )

    # 状态筛选
    if status:
        query = query.filter(Task.status == status)

    # 排序
    if sort_by:
        order_column = getattr(Task, sort_by, None)
        if order_column is not None:
            if sort_order == "asc":
                query = query.order_by(order_column.asc())
            else:
                query = query.order_by(order_column.desc())
    else:
        query = query.order_by(Task.created_at.desc())

    total = query.count()
    tasks = query.offset(skip).limit(limit).all()

    return {
        "total": total,
        "tasks": [{
            "id": task.id,
            "name": task.name,
            "description": task.description,
            "status": task.status,
            "created_at": task.created_at,
            "updated_at": task.updated_at
        } for task in tasks]
    }

# 4. 获取任务详情
@router.get("/task/{task_id}")
async def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    process_steps = db.query(ProcessStep).filter(ProcessStep.task_id == task_id).order_by(ProcessStep.step_order).all()
    result_files = db.query(ResultFile).filter(ResultFile.task_id == task_id).all()

    return {
        "id": task.id,
        "name": task.name,
        "description": task.description,
        "status": task.status,
        "created_at": task.created_at,
        "updated_at": task.updated_at,
        "process_steps": [{
            "id": step.id,
            "step_order": step.step_order,
            "step_type": step.step_type,
            "config": step.config
        } for step in process_steps],
        "result_files": [{
            "id": file.id,
            "filename": file.filename,
            "file_path": file.file_path,
            "file_type": file.file_type
        } for file in result_files]
    }

# 5. 删除任务接口
@router.delete("/task/{task_id}")
async def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    # 删除关联的处理步骤
    db.query(ProcessStep).filter(ProcessStep.task_id == task_id).delete()
    # 删除关联的结果文件记录
    db.query(ResultFile).filter(ResultFile.task_id == task_id).delete()
    # 删除任务
    db.delete(task)
    db.commit()

    return {"message": "任务删除成功"}

# 6. 文件下载接口
@router.get("/export/{result_id}")
async def export_result(result_id: int, db: Session = Depends(get_db)):
    result_file = db.query(ResultFile).filter(ResultFile.id == result_id).first()
    if not result_file:
        raise HTTPException(status_code=404, detail="结果文件不存在")

    file_path = result_file.file_path
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="文件已被删除或移动")

    # 根据文件扩展名设置 MIME 类型
    ext = os.path.splitext(file_path)[1].lower()
    media_type_map = {
        '.csv': 'text/csv',
        '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        '.xls': 'application/vnd.ms-excel',
        '.txt': 'text/plain',
        '.json': 'application/json',
    }
    media_type = media_type_map.get(ext, 'application/octet-stream')

    return FileResponse(
        path=file_path,
        filename=result_file.filename,
        media_type=media_type
    )

# 7. 数据对比接口
@router.post("/compare/")
async def compare_data(file1: UploadFile = File(...), file2: UploadFile = File(...), db: Session = Depends(get_db)):
    # 保存上传的两个文件
    upload_dir = "static/comparisons"
    os.makedirs(upload_dir, exist_ok=True)

    # 生成唯一文件名
    file1_ext = os.path.splitext(file1.filename)[1]
    file1_name = f"{uuid.uuid4()}{file1_ext}"
    file1_path = os.path.join(upload_dir, file1_name)

    file2_ext = os.path.splitext(file2.filename)[1]
    file2_name = f"{uuid.uuid4()}{file2_ext}"
    file2_path = os.path.join(upload_dir, file2_name)

    # 保存文件
    with open(file1_path, "wb") as buffer:
        shutil.copyfileobj(file1.file, buffer)

    with open(file2_path, "wb") as buffer:
        shutil.copyfileobj(file2.file, buffer)

    # 读取文件进行对比
    try:
        # 读取文件1
        file1_ext = file1_ext.lower()
        if file1_ext in ['.xlsx', '.xls']:
            df1 = pd.read_excel(file1_path)
        elif file1_ext == '.csv':
            df1 = pd.read_csv(file1_path)
        elif file1_ext == '.txt':
            df1 = pd.read_csv(file1_path, sep='\t')
        else:
            df1 = pd.read_csv(file1_path)

        # 读取文件2
        file2_ext_lower = file2_ext.lower()
        if file2_ext_lower in ['.xlsx', '.xls']:
            df2 = pd.read_excel(file2_path)
        elif file2_ext_lower == '.csv':
            df2 = pd.read_csv(file2_path)
        elif file2_ext_lower == '.txt':
            df2 = pd.read_csv(file2_path, sep='\t')
        else:
            df2 = pd.read_csv(file2_path)

        # 统一列名为字符串类型，避免类型不匹配
        df1.columns = [str(c) for c in df1.columns]
        df2.columns = [str(c) for c in df2.columns]

        # 执行对比
        differences = []

        # 对比列名
        cols1 = set(df1.columns)
        cols2 = set(df2.columns)

        # 文件1独有的列
        for col in sorted(cols1 - cols2):
            differences.append({
                "field": col,
                "file1_value": "存在",
                "file2_value": "不存在",
                "diff_type": "field_diff",
                "description": f"列 '{col}' 仅存在于文件1"
            })

        # 文件2独有的列
        for col in sorted(cols2 - cols1):
            differences.append({
                "field": col,
                "file1_value": "不存在",
                "file2_value": "存在",
                "diff_type": "field_diff",
                "description": f"列 '{col}' 仅存在于文件2"
            })

        # 对比共有列的值
        common_cols = sorted(list(cols1 & cols2))
        max_rows = max(len(df1), len(df2))
        compare_limit = min(max_rows, 100)  # 限制对比前100行

        for col in common_cols:
            for i in range(compare_limit):
                val1 = df1[col].iloc[i] if i < len(df1) else None
                val2 = df2[col].iloc[i] if i < len(df2) else None

                # 处理NaN值的一致性
                val1_is_na = pd.isna(val1)
                val2_is_na = pd.isna(val2)

                if val1_is_na and val2_is_na:
                    continue  # 两者都是空值，视为相同
                if val1_is_na != val2_is_na:
                    str_val1 = "" if val1_is_na else str(val1)
                    str_val2 = "" if val2_is_na else str(val2)
                    differences.append({
                        "field": f"{col} (行{i+1})",
                        "file1_value": str_val1[:100] if len(str_val1) > 100 else str_val1,
                        "file2_value": str_val2[:100] if len(str_val2) > 100 else str_val2,
                        "diff_type": "value_diff",
                        "description": f"列 '{col}' 第{i+1}行: 一方为空值"
                    })
                else:
                    str_val1 = str(val1)
                    str_val2 = str(val2)
                    if str_val1 != str_val2:
                        differences.append({
                            "field": f"{col} (行{i+1})",
                            "file1_value": str_val1[:100] if len(str_val1) > 100 else str_val1,
                            "file2_value": str_val2[:100] if len(str_val2) > 100 else str_val2,
                            "diff_type": "value_diff",
                            "description": f"列 '{col}' 第{i+1}行值不同"
                        })

        # 对比行数
        if len(df1) != len(df2):
            differences.append({
                "field": "总行数",
                "file1_value": str(len(df1)),
                "file2_value": str(len(df2)),
                "diff_type": "row_diff",
                "description": f"文件1有 {len(df1)} 行，文件2有 {len(df2)} 行"
            })

        comparison_result = {
            "file1": file1.filename,
            "file2": file2.filename,
            "differences": differences[:200]  # 限制返回200条差异
        }
        comparison_status = "completed"

    except Exception as e:
        # 如果对比失败，返回错误信息
        comparison_result = {
            "file1": file1.filename,
            "file2": file2.filename,
            "differences": [{
                "field": "对比错误",
                "file1_value": str(e),
                "file2_value": "",
                "diff_type": "value_diff",
                "description": f"文件对比过程中发生错误: {str(e)}"
            }]
        }
        comparison_status = "failed"

    # 创建对比记录
    comparison = DataComparison(
        name=f"对比: {file1.filename} vs {file2.filename}",
        file1_path=file1_path,
        file2_path=file2_path,
        status=comparison_status
    )
    comparison.comparison_result = comparison_result
    db.add(comparison)
    db.commit()
    db.refresh(comparison)

    return {
        "comparison_id": comparison.id,
        "result": comparison_result,
        "message": "数据对比完成"
    }

# 8. 获取历史任务列表（支持搜索、日期筛选、类型筛选）
@router.get("/history/")
async def get_history(
    skip: int = 0,
    limit: int = 10,
    search: str = None,
    date_from: str = None,
    date_to: str = None,
    task_type: str = None,
    sort_by: str = None,
    sort_order: str = "desc",
    db: Session = Depends(get_db)
):
    query = db.query(Task).filter(Task.status == "completed")

    # 搜索功能
    if search:
        query = query.filter(
            (Task.name.contains(search)) | (Task.description.contains(search))
        )

    # 日期范围筛选
    if date_from:
        try:
            from_date = datetime.fromisoformat(date_from.replace('Z', '+00:00'))
            query = query.filter(Task.created_at >= from_date)
        except (ValueError, AttributeError):
            pass

    if date_to:
        try:
            to_date = datetime.fromisoformat(date_to.replace('Z', '+00:00'))
            query = query.filter(Task.created_at <= to_date)
        except (ValueError, AttributeError):
            pass

    # 任务类型筛选（通过关联的处理步骤类型）
    if task_type:
        # 查找包含指定类型处理步骤的任务
        matching_task_ids = db.query(ProcessStep.task_id).filter(
            ProcessStep.step_type == task_type
        ).distinct().subquery()
        query = query.filter(Task.id.in_(matching_task_ids))

    # 排序
    if sort_by:
        order_column = getattr(Task, sort_by, None)
        if order_column is not None:
            if sort_order == "asc":
                query = query.order_by(order_column.asc())
            else:
                query = query.order_by(order_column.desc())
    else:
        query = query.order_by(Task.updated_at.desc())

    total = query.count()
    tasks = query.offset(skip).limit(limit).all()

    return {
        "total": total,
        "tasks": [{
            "id": task.id,
            "name": task.name,
            "description": task.description,
            "status": task.status,
            "created_at": task.created_at,
            "updated_at": task.updated_at
        } for task in tasks]
    }

# 9. 获取统计数据接口
@router.get("/stats/")
async def get_stats(db: Session = Depends(get_db)):
    total_tasks = db.query(Task).count()
    completed_tasks = db.query(Task).filter(Task.status == "completed").count()
    pending_tasks = db.query(Task).filter(Task.status == "pending").count()
    processing_tasks = db.query(Task).filter(Task.status == "processing").count()
    failed_tasks = db.query(Task).filter(Task.status == "failed").count()
    total_comparisons = db.query(DataComparison).count()

    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "processing_tasks": processing_tasks,
        "failed_tasks": failed_tasks,
        "total_comparisons": total_comparisons
    }
