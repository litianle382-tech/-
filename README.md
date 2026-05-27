# TIX 威胁情报分析平台

企业级威胁情报管理与分析系统，支持 STIX 2.1 标准、MITRE ATT&CK 映射、多源情报聚合。

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 (Composition API) + Vite + Pinia + Vue Router + ECharts 6 |
| 后端 | Python FastAPI + Uvicorn + SQLAlchemy + Pydantic |
| 数据库 | MySQL 8.0 |
| 定时任务 | APScheduler |
| 情报标准 | STIX 2.1 / MITRE ATT&CK Enterprise v16 |
| 认证 | JWT (JSON Web Token) + PBKDF2-SHA256 |

## 项目目录结构

```
威胁情报(何)/
├── backend/                    # 后端 (FastAPI)
│   ├── app.py                  # 应用入口 + CORS + 生命周期
│   ├── config.py               # 配置管理（支持 .env）
│   ├── scheduler.py            # APScheduler 定时调度
│   ├── seed_attack.py          # ATT&CK 数据初始化脚本
│   ├── requirements.txt        # Python 依赖
│   ├── models/                 # SQLAlchemy 数据模型 (7张表)
│   ├── schemas/                # Pydantic 请求/响应模型
│   ├── api/                    # 路由层 (7个模块)
│   │   ├── auth.py             # 用户注册/登录
│   │   ├── alerts.py           # 告警CRUD + 批量处置 + CSV导出
│   │   ├── dashboard.py        # 仪表盘统计/趋势/来源分布
│   │   ├── enrichment.py       # IP地理位置画像
│   │   ├── intelligence.py     # 多源情报采集（管理员）
│   │   ├── stix.py             # STIX 2.1 导入导出
│   │   └── attck.py            # ATT&CK 技战术矩阵
│   ├── services/               # 业务逻辑层
│   │   ├── crawler/            # 多源爬虫引擎
│   │   │   ├── base.py         # 爬虫基类（校验/去重/入库）
│   │   │   ├── feodo.py        # Feodo Tracker (C&C Botnet IP)
│   │   │   ├── urlhaus.py      # URLhaus (恶意URL)
│   │   │   ├── threatfox.py    # ThreatFox (多类型IOC)
│   │   │   └── alienvault.py   # AlienVault OTX (需API Key)
│   │   ├── scoring.py          # 四维加权威胁评分引擎
│   │   ├── stix_converter.py   # STIX 2.1 双向转换器
│   │   └── attck_mapper.py     # ATT&CK 映射规则
│   └── middleware/auth.py      # JWT 认证 + 角色鉴权
├── frontend/                   # 前端 (Vue 3)
│   └── src/
│       ├── views/              # 6个页面组件
│       │   ├── Login.vue       # 粒子动画登录/注册
│       │   ├── Layout.vue      # 响应式侧边栏布局
│       │   ├── Dashboard.vue   # 态势感知大屏 (KPI+图表)
│       │   ├── Alerts.vue      # 告警研判管理
│       │   ├── Intelligence.vue # 情报采集面板
│       │   ├── Attack.vue      # ATT&CK 热力图矩阵
│       │   ├── Stix.vue        # STIX 导入导出
│       │   └── Reports.vue     # 审计报表导出
│       ├── api/index.js        # Axios 封装 (代理转发)
│       ├── router/index.js     # Vue Router (含鉴权守卫)
│       └── store/index.js      # Pinia 用户状态管理
├── database/schema.sql         # 完整 DDL (7张表 + 索引)
└── .env.example                # 环境变量示例
```

## 快速开始

### 1. 环境准备

- Python 3.x
- Node.js 24+
- MySQL 8.0
- 安装后端依赖: `pip install -r backend/requirements.txt`

### 2. 数据库初始化

```bash
# 创建数据库并导入表结构
mysql -u root -p < database/schema.sql

# 初始化 ATT&CK 技战术数据
python -m backend.seed_attack
```

### 3. 启动后端

```bash
uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000
```

API 文档: http://127.0.0.1:8000/docs

### 4. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端页面: http://127.0.0.1:5173

### 默认管理员账号

| 用户名 | 密码 | 角色 |
|--------|------|------|
| admin | admin123 | admin (管理员) |

### 角色权限说明

| 角色 | 权限范围 |
|------|----------|
| **admin** (管理员) | 全部权限：情报采集、批量处置、STIX 导入导出、告警处置、误报标记、ATT&CK 映射、CSV 报表导出、仪表盘查看 |
| **analyst** (分析师) | 操作权限：告警处置、误报标记、ATT&CK 映射、CSV 报表导出、IP 画像查询、仪表盘查看。无情报采集、批量处置、STIX 导入权限 |
| **viewer** (只读) | 查看权限：仪表盘统计、告警列表浏览、ATT&CK 矩阵查看、IP 画像查询。无法执行任何写操作 |

## 核心功能

| 功能 | 说明 |
|------|------|
| 态势感知大屏 | KPI指标卡 + 威胁关联图谱 + 风险分布 + 趋势折线图 |
| 告警研判 | 多条件筛选 + 分页浏览 + 批量处置 + IP画像 + ATT&CK映射 |
| 多源情报采集 | 3个免 Key 开源源 (Feodo/URLhaus/ThreatFox) + 1个可选源 (AlienVault OTX) |
| IP 威胁画像 | ip-api.com 地理定位查询 |
| ATT&CK 矩阵 | 14阶段 × 48技术热力图 + 战术钻取 + 告警自动映射 |
| STIX 2.1 | Bundle JSON 导入/导出，符合 OASIS 标准 |
| 安全报表 | CSV 格式一键导出 (UTF-8 BOM) |

## 配置说明

复制 `.env.example` 为 `.env` 并修改配置:

```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=你的数据库密码
DB_NAME=threat_intel_db
SECRET_KEY=请替换为随机密钥
ACCESS_TOKEN_EXPIRE=480
ENABLE_SCHEDULER=false  # true=启用定时自动采集, false=仅手动
OTX_API_KEY=            # AlienVault OTX API Key (可选)
```

## 接口鉴权说明

| 接口 | 权限要求 |
|------|----------|
| 注册/登录 | 无需认证 |
| 仪表盘统计/告警查询/ATT&CK查看/IP画像/STIX导出 | 登录用户 (admin/analyst/viewer) |
| 单条告警处置/误报标记/ATT&CK映射/CSV导出 | operator (admin/analyst) |
| 情报采集/批量处置/STIX导入 | 管理员 (admin only) |
