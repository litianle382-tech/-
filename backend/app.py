"""威胁情报管理系统 (TIX) - FastAPI 入口"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import SECRET_KEY, ALGORITHM

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 先导入所有模型, 确保 Base.metadata 知晓全部表, 再执行 create_all
from backend.models import Base, engine
from backend.models import user as _u
from backend.models import alert as _a
from backend.models import attack_pattern as _ap
from backend.models import crawl_log as _cl
from backend.models import threat_actor as _ta

# 创建所有表 (仅用于开发环境; 生产环境请使用 database/schema.sql 初始化)
Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理 - 按需启动调度器"""
    from backend.config import ENABLE_SCHEDULER
    logger.info("TIX 威胁情报平台启动中...")

    scheduler_started = False
    if ENABLE_SCHEDULER:
        try:
            from backend.scheduler import start_scheduler, stop_scheduler
            start_scheduler()
            scheduler_started = True
            logger.info("定时任务调度器已就绪 (ENABLE_SCHEDULER=true)")
        except Exception as e:
            logger.warning(f"调度器启动失败: {e}")
    else:
        logger.info("调度器已禁用 (ENABLE_SCHEDULER=false), 仅支持手动触发采集")

    yield

    if scheduler_started:
        from backend.scheduler import stop_scheduler
        stop_scheduler()
        logger.info("调度器已关闭")


app = FastAPI(
    title="TIX 威胁情报分析平台",
    description="企业级威胁情报管理与分析系统 - 支持STIX 2.1标准、MITRE ATT&CK映射、多源情报聚合",
    version="2.0.0",
    lifespan=lifespan,
)

# CORS 配置 — 仅允许本地开发环境
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
from backend.api.auth import router as auth_router
from backend.api.alerts import router as alerts_router
from backend.api.dashboard import router as dashboard_router
from backend.api.enrichment import router as enrichment_router
from backend.api.intelligence import router as intelligence_router
from backend.api.stix import router as stix_router
from backend.api.attck import router as attack_router

app.include_router(auth_router)
app.include_router(alerts_router)
app.include_router(dashboard_router)
app.include_router(enrichment_router)
app.include_router(intelligence_router)
app.include_router(stix_router)
app.include_router(attack_router)


@app.get("/")
def root():
    return {
        "service": "TIX 威胁情报分析平台",
        "version": "2.0.0",
        "docs": "/docs",
    }


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "TIX Threat Intelligence Platform"}
