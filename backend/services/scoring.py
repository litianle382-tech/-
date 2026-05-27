"""多维度威胁评分引擎

评分模型:
  final_score = w1*S_src + w2*S_time + w3*S_sev + w4*S_corr

  S_src  : 情报源可信度 (A=100, B=80, C=60, D=40, E=20, F=0)
  S_time : 时效性 (24h内=100, 7天内=80, 30天内=50, 更久=20)
  S_sev  : 危害等级 (严重=100, 高危=75, 中危=50, 低危=25)
  S_corr : 关联广度 (>=5源=100, >=3源=80, >=2源=60, 单源=30)

权重:  w1=0.30, w2=0.25, w3=0.30, w4=0.15
"""
from datetime import datetime, timezone, timedelta

RELIABILITY_SCORE = {'A': 100, 'B': 80, 'C': 60, 'D': 40, 'E': 20, 'F': 0}
SEVERITY_SCORE = {'严重': 100, '高危': 75, '中危': 50, '低危': 25}


def calc_freshness_score(created_at: datetime) -> int:
    """计算时效性分数"""
    if not created_at:
        return 50
    age = datetime.now(timezone.utc) - (created_at.replace(tzinfo=timezone.utc)
          if created_at.tzinfo is None else created_at)
    if age <= timedelta(hours=24):
        return 100
    if age <= timedelta(days=7):
        return 80
    if age <= timedelta(days=30):
        return 50
    return 20


def calc_correlation_score(source_count: int) -> int:
    """计算关联广度分数"""
    if source_count >= 5:
        return 100
    if source_count >= 3:
        return 80
    if source_count >= 2:
        return 60
    return 30


def calculate_threat_score(
    source_reliability: str = 'D',
    created_at: datetime = None,
    risk_level: str = '中危',
    source_count: int = 1,
) -> int:
    """综合威胁评分 (0-100)"""
    s_src = RELIABILITY_SCORE.get(source_reliability, 40)
    s_time = calc_freshness_score(created_at)
    s_sev = SEVERITY_SCORE.get(risk_level, 50)
    s_corr = calc_correlation_score(source_count)

    score = 0.30 * s_src + 0.25 * s_time + 0.30 * s_sev + 0.15 * s_corr
    return min(100, max(0, int(score)))
