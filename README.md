# 自动化测试平台

这是一个用于需求、评审、测试资产、执行、缺陷和报告管理的自动化测试平台工作区。

## 目录

- `backend/`: FastAPI + SQLAlchemy 后端。
- `frontend/`: Vue 3 + TypeScript + Vite 前端工作台。
- `docs/`: 需求、架构、数据库和接口设计文档。
- `scripts/`: 根目录维护脚本。

## 本地启动

后端可以用内置 SQLite 启动器运行，适合前端联调和本地预览：

```powershell
cd backend
.\.venv\Scripts\python run_local_sqlite.py
```

前端开发服务：

```powershell
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

默认地址：

- 前端：[http://127.0.0.1:5173](http://127.0.0.1:5173)
- 后端健康检查：[http://127.0.0.1:8000/api/v1/health](http://127.0.0.1:8000/api/v1/health)
- 后端 OpenAPI：[http://127.0.0.1:8000/api/v1/docs](http://127.0.0.1:8000/api/v1/docs)

## 一键检查

前后端服务已启动时，运行完整检查：

```powershell
.\scripts\check.ps1
```

完整检查包含：

- 后端 `pytest`
- 前端交互契约检查
- 前端 smoke 检查
- 前端 TypeScript 检查和生产构建

如果本地没有启动前后端服务，可跳过 smoke：

```powershell
.\scripts\check.ps1 -SkipSmoke
```

## 单独检查

后端：

```powershell
cd backend
.\.venv\Scripts\python -m pytest -q
```

前端：

```powershell
cd frontend
npm run interaction-contract
npm run smoke
npm run build
```

前端聚合检查：

```powershell
cd frontend
npm run check
```
