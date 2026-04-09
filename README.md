# Arboris | 面向长篇创作的 AI 辅助写作平台

![GitHub stars](https://img.shields.io/github/stars/t59688/arboris-novel?style=social)
![GitHub forks](https://img.shields.io/github/forks/t59688/arboris-novel?style=social)
![GitHub issues](https://img.shields.io/github/issues/t59688/arboris-novel)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Arboris 是一个面向长篇创作的 AI 写作平台，重点不是“替你一键写完”，而是帮助你稳定管理设定、拆解文本、组织大纲、生成章节草稿，并把世界观与创作上下文保持在同一条工作流里。

- 在线体验：[https://arboris.aozhiai.com](https://arboris.aozhiai.com)
- 详细使用说明：[使用说明.md](使用说明.md)
- 变更记录：[CHANGELOG.md](CHANGELOG.md)

## 当前版本重点

当前仓库的最新版本重点以 [CHANGELOG.md](CHANGELOG.md) 为准。当前 `Unreleased` 重点为：

- `NS-PE-GOLDEN-001`：PromptEngine Golden v1
- 新增可回放、可比对、哈希稳定的 prompt input golden 文件与生成器
- 增补 replay / determinism tests
- 后端测试覆盖率门槛保持 `>= 85%`

## 快速开始

### 推荐路径：Docker + MySQL

当前 canonical repo 的默认稳定启动路径是 Docker + MySQL。

```bash
cp deploy/.env.example .env
```

至少补齐这些配置：

- `SECRET_KEY`
- `OPENAI_API_KEY`
- `ADMIN_DEFAULT_PASSWORD`
- `MYSQL_ROOT_PASSWORD`
- `MYSQL_PASSWORD`

配置完成后，直接从 repo root 执行一条命令：

```bash
bash scripts/dev/run_quickstart_v1.sh
```

这个一键脚本会按顺序完成：

- 检查并初始化 `.env`（如果不存在则从 `deploy/.env.example` 复制）
- 如果 `frontend/dist` 已存在，则默认直接复用它并快速启动 `db` / `app`
- 只有在 `dist` 缺失，或你显式传入 `--rebuild-frontend` 时，才检查依赖健康度并进入前端重建
- 当前端重建被触发时，若依赖损坏、缺件，或上次中断导致 build binaries 不完整，则先尝试离线 `npm ci`，cache 缺件时再回退到带短重试时间的在线 `npm ci`
- 在需要时构建前端静态资源
- 默认复用现有 Docker image 快速启动 `db` 和 `app`
- 调用 `deploy/docker-compose.yml`
- 等待数据库与应用健康检查通过

如果你只是重复启动现有环境，脚本会直接走快路径，不再每次都重装前端依赖。

如果你刚修改过前端源码，或者想强制刷新静态资源，请改用：

```bash
bash scripts/dev/run_quickstart_v1.sh --rebuild-frontend
```

如果你要强制重建 Docker image，再启动 MySQL stack：

```bash
bash scripts/dev/run_docker_mysql_stack_v1.sh --build
```

如果脚本进入前端修复路径，它会先尝试离线缓存恢复；如果 cache 不完整，才会进入带短重试时间的在线安装。这样做是为了避免中断过的依赖树把 quickstart 卡在长时间无输出的重试里。

如果你只想看脚本拆解后的两段核心动作：

```bash
cd frontend
npm ci
npm run build
cd ..
bash scripts/dev/run_docker_mysql_stack_v1.sh
```

如果你要直接使用 compose：

```bash
docker compose -f deploy/docker-compose.yml --profile mysql up -d db app
docker compose -f deploy/docker-compose.yml --profile mysql ps
```

### 本地开发路径：SQLite

适合调试与前后端分开运行，不是默认部署路径。

先准备后端虚拟环境：

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd ..
```

确保 repo root 已有 `.env`，然后启动后端：

```bash
bash scripts/dev/run_backend_sqlite_v1.sh
```

前端开发服务器：

```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0 --port 1216
```

更多部署、导入、LLM、RAG、常见错误和运维流程，请直接看 [使用说明.md](使用说明.md)。

## 核心能力

- 小说项目与写作工作台：围绕项目、章节与蓝图组织创作流程
- 全局资源库：集中管理角色、世界观、派系与设定素材
- 小说导入与 AI 拆解：从文本中抽取角色、关系、时间线与设定
- 风格模板与商业化经验：把写作风格与市场策略作为可复用素材管理
- Resource Planner：生成并检查 cast、场景、道具与资源缺口
- Token Dashboard：查看 token 估算、记账与预算视图
- Inspiration Hub 批次种子：一次排程多条灵感输入，减少重复操作

## 开发者入口

### 目录速览

- `backend/`：FastAPI 后端与主要服务逻辑
- `frontend/`：Vue 3 + Vite 前端
- `deploy/`：Dockerfile、Compose 与部署相关配置
- `docs/`：架构、工作流、测试矩阵、升级与治理文档
- `scripts/`：开发脚本、guards、CI 与自动化入口

### 常用命令

后端测试：

```bash
pytest backend/tests
```

前端类型检查与单元测试：

```bash
cd frontend
npm run type-check
npm run test:unit
```

前端构建：

```bash
cd frontend
npm run build
```

## 文档导航

- [使用说明.md](使用说明.md)：部署、首次配置、功能操作、故障排查
- [CHANGELOG.md](CHANGELOG.md)：当前版本变更记录
- [docs/novel_workflow.md](docs/novel_workflow.md)：项目工作流入口
- [docs/arch/novel_system_architecture_atlas_v1.md](docs/arch/novel_system_architecture_atlas_v1.md)：架构总览
- [docs/qa/novel_system_vnext_test_matrix_v1.md](docs/qa/novel_system_vnext_test_matrix_v1.md)：测试矩阵与验证范围
- [docs/governance/README.md](docs/governance/README.md)：治理文档入口

## Canonical Boundary Note

这个仓库是 Novel System 的 canonical product root：

- host: `mac_a_gitstation`
- root: `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced`

边界规则只保留最小必要信息：

- 产品代码变更只能以这份 canonical repo 为 product truth
- `*-runner`、`*-maca-shadow`、以及其他 mirror / shadow / lookalike roots 都不是合法 product mutation target
- 如果你在处理 governance、taskcard、queue、evidence、seal 这类工作，请回到 repo 的 [AGENTS.md](AGENTS.md) 与 home-root docs/scripts-first flow

README 是 repo 入口文档，不是 runtime authority、promotion authority、也不是完整 governed execution 手册。
