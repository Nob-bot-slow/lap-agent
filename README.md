# 实验室预约系统（lap-agent）

基于 **FastAPI + Vue 3** 的实验室与设备预约管理平台，内置 **RAG 知识库 + LangGraph 智能助手**。用户可以在对话中直接查资料、查空实验室、甚至一句话完成预约。

`FastAPI` · `Vue 3` · `MySQL` · `Chroma` · `LangGraph`

---

## 功能特性

### 用户端

| 功能 | 说明 |
|---|---|
| 注册 / 登录 | JWT 认证，token 存在前端 localStorage |
| 个人信息 | 查看、修改资料，上传头像 |
| 修改密码 | 校验原密码后更新 |
| 实验室浏览 | 查看开放实验室、容量、位置、开放时间 |
| 设备查询 | 按实验室查看设备清单与状态 |
| 预约实验室 / 设备 | 选择日期与时间段提交，等待管理员审核 |
| 我的预约 | 查看预约记录与审核状态，可主动取消 |
| AI 智能助手 | 流式对话，支持资料问答与自然语言预约 |

### 管理端

| 功能 | 说明 |
|---|---|
| 用户管理 | 列表、新增、编辑、删除、启用/禁用 |
| 实验室管理 | 增删改查，维护开放时间与容量 |
| 设备管理 | 增删改查，关联所属实验室 |
| 预约审核 | 通过 / 拒绝预约，查看全部预约记录 |

### 预约状态流转

```
提交 → 0 待审核 ─┬→ 1 已通过（到期后自动置为失效）
                ├→ 2 已拒绝
                └→ 3 已取消（用户主动取消）
```

后端启动时会拉起一个后台协程 `run_expire_scan()`，定时扫描已过期的预约并自动维护状态，无需手动处理。

---

## 技术栈

| 层次 | 技术选型 |
|---|---|
| 后端框架 | FastAPI 0.115 + Uvicorn |
| ORM / 数据库 | SQLAlchemy 2.0 + MySQL（PyMySQL 驱动） |
| 认证 | PyJWT + bcrypt |
| 前端框架 | Vue 3.5 + Vue Router + Vite |
| UI 组件库 | Element Plus |
| 向量数据库 | Chroma（Docker 部署） |
| 嵌入模型 | 硅基流动 `BAAI/bge-m3`（1024 维） |
| 对话模型 | 小米 MiMo（OpenAI 兼容接口） |
| Agent 编排 | LangGraph + LangChain Tools |

---

## 目录结构

```
lap-agent/
├── backend/
│   ├── app/
│   │   ├── api/            # 路由层：auth / userdetail / lab / equipment / reservation / files / ai
│   │   ├── services/       # 业务层：CRUD、预约、RAG 检索、Agent 编排
│   │   ├── models/         # SQLAlchemy 模型：User / Lab / Equipment / Reservation
│   │   ├── schemas/        # Pydantic 校验模型
│   │   ├── common/         # 统一响应体、全局异常处理
│   │   ├── dependencies/   # 鉴权依赖 get_current_user
│   │   ├── utils/          # JWT、密码加密
│   │   ├── config.py       # 配置（读取 .env）
│   │   ├── database.py     # 引擎与会话
│   │   └── main.py         # 应用入口
│   ├── data/
│   │   ├── kb/             # 知识库语料（Markdown，一主题一文件）
│   │   └── chroma/         # 旧版本地向量库（已废弃，改用 Docker）
│   ├── uploads/            # 用户上传文件（不入库）
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/            # axios 封装
│   │   ├── layouts/        # 后台整体布局与侧边栏
│   │   ├── views/          # 页面组件
│   │   ├── router/         # 路由与登录守卫
│   │   └── utils/          # token 存取
│   └── vite.config.js      # 开发代理配置
├── docker-compose.yml      # Chroma 向量库容器编排
├── pyproject.toml          # uv 依赖清单
└── uv.lock
```

---

## 快速开始

### 前置要求

| 依赖 | 版本要求 | 说明 |
|---|---|---|
| Python | >= 3.13 | 推荐用 [uv](https://docs.astral.sh/uv/) 管理虚拟环境 |
| Node.js | ^22.18.0 或 >= 24.12.0 | 前端构建 |
| MySQL | 8.0+ | 需提前建好空库 |
| Docker Desktop | 任意近期版本 | 用于运行 Chroma 向量库（需自带 compose 插件） |

### 1. 克隆项目

```bash
git clone https://github.com/Nob-bot-slow/lap-agent.git
cd lap-agent
```

### 2. 安装后端依赖

```bash
# 使用 uv（推荐）
uv sync

# 或使用 pip
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r backend/requirements.txt
```

### 3. 配置环境变量

复制模板并填入真实值：

```bash
copy backend\.env.example backend\.env
```

配置项说明：

| 变量 | 必填 | 说明 |
|---|---|---|
| `DATABASE_URL` | 是 | `mysql+pymysql://用户:密码@127.0.0.1:3308/lab_agent?charset=utf8mb4` |
| `JWT_SECRET_KEY` | 是 | 签名密钥，生产环境请换成随机长字符串 |
| `JWT_EXPIRE_HOURS` | 否 | token 有效期，默认 24（小时） |
| `JWT_ALGORITHM` | 否 | 默认 HS256 |
| `LLM_API_KEY` | 是 | 对话模型 API Key |
| `LLM_MODEL` | 是 | 对话模型名称 |
| `LLM_BASE_URL` | 是 | OpenAI 兼容接口地址 |
| `EMBEDDING_API_KEY` | 是 | 嵌入模型 API Key |
| `EMBEDDING_BASE_URL` | 否 | 默认 `https://api.siliconflow.cn/v1` |
| `EMBEDDING_MODEL` | 否 | 默认 `BAAI/bge-m3` |
| `CHROMA_HOST` | 否 | 默认 `127.0.0.1` |
| `CHROMA_PORT` | 否 | **默认 8002，不要改成 8000** |

> 对话模型和嵌入模型可以用不同服务商，两者的 `BASE_URL` 与 `API_KEY` 相互独立。

### 4. 启动依赖容器（MySQL + Chroma）

项目根目录已内置 `docker-compose.yml`，一条命令拉起数据库和向量库：

```bash
docker compose up -d
```

| 容器名 | 端口映射 | 用途 | 数据卷 |
|---|---|---|---|
| `lap-agent-mysql` | 3308 → 3306 | MySQL 8.4 | `lap-agent_mysql-data` |
| `lap-agent-chroma` | 8002 → 8000 | Chroma 向量库 | `lap-agent_chroma-data` |

MySQL 首次启动会自动创建 `lab_agent` 库（由 `MYSQL_DATABASE` 指定）；表结构也不用手建，应用启动时会调用 `Base.metadata.create_all()` 自动创建。

验证两个服务都正常：

```bash
docker compose ps
curl http://127.0.0.1:8002/api/v2/heartbeat
```

Chroma 返回 `{"nanosecond heartbeat": ...}` 即为正常。注意 Chroma 1.x 已废弃 v1 接口，请求 `/api/v1/heartbeat` 会返回 `Unimplemented`。

**端口为何这样分配**：8000 是 FastAPI 自己的端口，绝不能与容器共用；8002 与 3308 是为了避开本机其他项目的同名服务（占 8001 的旧 Chroma、占 3307 的 deepsearch MySQL）。如需改端口，`docker-compose.yml` 的 `ports` 与 `.env` 里的 `CHROMA_PORT` / `DATABASE_URL` 必须同步修改。

**MySQL 密码**：`docker-compose.yml` 中写的是 `${DB_ROOT_PASSWORD:-root}`，默认 `root`。注意 compose 读取的是**项目根目录**的 `.env`，不是 `backend/.env`——要自定义密码，在项目根新建 `.env` 写 `DB_ROOT_PASSWORD=你的密码`，并同步修改 `backend/.env` 里 `DATABASE_URL` 的密码部分。

### 5. 启动后端

**必须在项目根目录执行**（代码里的 import 路径是 `backend.app.xxx`）：

```bash
uv run uvicorn backend.app.main:app --reload --port 8000
```

启动成功后访问 http://127.0.0.1:8000/docs 查看自动生成的接口文档。

首次启动时，如果知识库 collection 为空，会自动把 `backend/data/kb/*.md` 切片并写入向量库。

### 6. 启动前端

```bash
cd frontend
npm install
npm run dev
```

打开 http://localhost:5173 即可。

---

## 端口一览

| 端口 | 服务 | 说明 |
|---|---|---|
| 8000 | FastAPI 后端 | 提供 `/api` 与 `/uploads` |
| 5173 | Vite 开发服务器 | 通过 proxy 转发 `/api`、`/uploads` 到 8000 |
| 8002 | Chroma（宿主机） | 容器 `lap-agent-chroma`，内部监听 8000 |
| 3308 | MySQL（宿主机） | 容器 `lap-agent-mysql`，内部监听 3306 |

前端开发环境统一走 Vite 代理（同源请求），因此 `frontend/.env.development` 里的 `VITE_API_BASE_URL` **保持为空**，填入真实地址反而会绕过代理造成跨域。

---

## API 概览

所有接口以 `/api` 为统一前缀，统一响应格式：

```json
{ "code": 200, "message": "success", "data": {} }
```

| 模块 | 方法与路径 | 说明 |
|---|---|---|
| 认证 | `POST /api/auth/register` | 注册 |
| | `POST /api/auth/login` | 登录，返回 JWT |
| 用户 | `GET /api/userdetail/me` | 获取当前用户信息 |
| | `PUT /api/userdetail/me` | 修改个人信息 |
| | `PUT /api/userdetail/password` | 修改密码 |
| | `GET /api/userdetail/list` | 用户列表（管理端） |
| | `POST /api/userdetail` | 新增用户（管理端） |
| | `PUT /api/userdetail/{id}` | 编辑用户（管理端） |
| | `DELETE /api/userdetail/{id}` | 删除用户（管理端） |
| 实验室 | `GET /api/lab/list` | 实验室分页列表 |
| | `GET /api/lab/{id}` | 实验室详情 |
| | `POST /api/lab` | 新增（管理端） |
| | `PUT /api/lab/{id}` | 编辑（管理端） |
| | `DELETE /api/lab/{id}` | 删除（管理端） |
| 设备 | `GET /api/equipment/list` | 设备分页列表 |
| | `POST /api/equipment` | 新增（管理端） |
| | `PUT /api/equipment/{id}` | 编辑（管理端） |
| | `DELETE /api/equipment/{id}` | 删除（管理端） |
| 预约 | `GET /api/reservation/list` | 预约列表 |
| | `POST /api/reservation` | 提交预约 |
| | `PUT /api/reservation/{id}/cancel` | 取消预约 |
| | `PUT /api/reservation/{id}/audit` | 审核预约（管理端） |
| 文件 | `POST /api/files/upload` | 上传文件（≤100MB，白名单后缀） |
| AI | `POST /api/ai/chat/stream` | 智能助手（SSE 流式返回） |

除注册、登录外，所有接口均需在请求头携带：

```
Authorization: Bearer <token>
```

---

## 智能助手实现说明

`/api/ai/chat/stream` 基于 **LangGraph** 编排一个工具调用型 Agent，通过 SSE 把推理过程与回答实时推给前端（Vite 代理已针对 `text/event-stream` 关闭缓冲）。

Agent 可调用的工具：

| 工具 | 作用 |
|---|---|
| `search_lab_docs` | RAG 检索知识库（预约规则、开放时间、设备使用、安全规范） |
| `list_open_labs` | 查询当前开放实验室，支持关键词 |
| `list_lab_equipments` | 查询指定实验室的设备清单 |
| `create_lab_reservation` | 以自然语言直接创建预约 |
| `get_today` | 获取当前日期，用于解析"明天下午"这类相对时间 |

RAG 链路：用户提问 → 向量检索 `n_results=5` → 距离转相似度 `score = 1/(1+dist)` → 过滤阈值 0.5 → 取前 2 条拼入上下文 → 交给对话模型。

**修改知识库后需要重建 collection**，否则新内容不会生效：

```bash
# 在项目根目录执行，清空 collection 后重启后端即可自动重新灌库
uv run python -c "import chromadb; chromadb.HttpClient(host='127.0.0.1', port=8002).delete_collection('lab_kb')"
```

更换嵌入模型或距离度量同样必须重建——向量维度和语义空间变了，旧向量无法复用。

---

## 常见问题

**登录时浏览器报 CORS 错误，后端日志却显示 404 / 500？**

九成是端口冲突：Chroma 容器若映射到宿主机的 8000，会抢走本该属于 FastAPI 的请求，返回的响应没有 CORS 头，浏览器就显示成跨域错误。确认 `docker-compose.yml` 中的端口映射为 `8002:8000`，且 `.env` 的 `CHROMA_PORT` 与之保持一致。

**接口返回 500 但控制台没有堆栈？**

已配置 `logging.basicConfig` 与 `logger.exception`，正常会有完整堆栈。若仍是空的，检查是否被自定义异常处理器吞掉——`global_exception_handler` 注册在最外层，它会手动补 CORS 头，避免 500 被浏览器误报成跨域。

**前端请求变成了跨域，代理没生效？**

检查 `frontend/.env.development` 中 `VITE_API_BASE_URL` 是否为空。留空才会走 `vite.config.js` 里配的 `/api` 代理。

**后端起不来，提示 `ModuleNotFoundError: No module named 'backend'`？**

启动目录不对。必须在项目根目录（含 `pyproject.toml` 那层）执行 uvicorn，不能在 `backend/` 目录里启动。

**改了 `backend/data/kb/*.md`，AI 还是答旧内容？**

灌库逻辑只在 collection 为空时触发一次。按上一节清空 collection 后重启后端即可。

**上传文件失败？**

仅允许 `.jpg .jpeg .png .gif .webp .pdf .doc .docx .xls .xlsx .zip`，单文件上限 100MB。

---

## 已知待改进

- 文件上传接口尚未做登录校验
- `username` 未加数据库唯一约束，并发注册可能重复
- 更新用户资料时使用 `exclude_none`，导致字段无法被清空
- RAG 使用 L2 距离，阈值 0.5 不够稳定，后续可切换 cosine 度量
- 多轮追问时 query 未做改写，检索召回偏低
- 知识库无命中时缺少兜底话术，模型可能编造内容

欢迎提 Issue 或直接提交 PR。

---

## 说明

本项目为学习实践项目，代码结构与实现思路可自由参考。请勿将真实 API Key、数据库密码提交到仓库——`backend/.env` 已在 `.gitignore` 中排除。
