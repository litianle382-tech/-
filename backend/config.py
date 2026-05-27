"""应用配置管理"""
from decouple import config

# 数据库
DB_CONFIG = {
    'host': config('DB_HOST', default='127.0.0.1'),
    'port': config('DB_PORT', default=3306, cast=int),
    'user': config('DB_USER', default='root'),
    'password': config('DB_PASSWORD', default='111111'),
    'database': config('DB_NAME', default='threat_intel_db'),
}

# JWT
SECRET_KEY = config('SECRET_KEY', default='tix-threat-intel-secret-key-2026')
ALGORITHM = 'HS256'
ACCESS_TOKEN_EXPIRE_MINUTES = config('ACCESS_TOKEN_EXPIRE', default=480, cast=int)

# 数据库连接 URL
DATABASE_URL = (
    f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
    f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    f"?charset=utf8mb4"
)

# 情报源 API 密钥
OTX_API_KEY = config('OTX_API_KEY', default='')

# 调度器开关 (true=启动定时采集, false=仅手动触发)
ENABLE_SCHEDULER = config('ENABLE_SCHEDULER', default=False, cast=bool)
