"""爬虫基类 —— 定义统一采集->清洗->入库流程"""
import logging
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from backend.models.alert import Alert
from backend.models.crawl_log import CrawlLog
from backend.services.scoring import calculate_threat_score

logger = logging.getLogger(__name__)


class BaseCrawler(ABC):
    """OSINT爬虫抽象基类"""

    source_name: str = ""
    display_name: str = ""
    source_reliability: str = "C"  # A-F

    def __init__(self, db: Session):
        self.db = db
        self.stats = {"fetched": 0, "new": 0, "duplicate": 0}

    @abstractmethod
    def fetch(self) -> list[dict]:
        """从数据源抓取原始数据，返回标准化的IOC列表
        每条记录: {ioc_type, ioc_value, event_type, risk_level, description, tags}
        """

    def normalize(self, raw_item: dict) -> dict:
        """规范化处理"""
        return {
            "ioc_type": raw_item.get("ioc_type", "ipv4"),
            "ioc_value": raw_item.get("ioc_value", "").strip(),
            "event_type": raw_item.get("event_type", "未知威胁"),
            "risk_level": raw_item.get("risk_level", "中危"),
            "threat_score": raw_item.get("threat_score", 50),
            "source": self.source_name,
            "source_reliability": self.source_reliability,
            "description": raw_item.get("description", ""),
            "tags": raw_item.get("tags", []),
            "raw_data": raw_item,
        }

    def _is_valid_ioc(self, ioc_type: str, value: str) -> bool:
        """验证 IOC 值的基本有效性"""
        if not value or len(value) > 500:
            return False
        v = value.lower().strip()
        # 过滤掉明显的表头/占位符
        header_values = {'dst_ip', 'ip', 'destination', 'url', 'domain', 'host',
                         'src_ip', 'ip_address', 'indicator', 'ioc', 'none', 'null', 'n/a'}
        if v in header_values:
            return False
        # 基本格式校验
        if ioc_type == 'ipv4':
            parts = v.split('.')
            if len(parts) != 4:
                return False
            try:
                return all(0 <= int(p) <= 255 for p in parts)
            except ValueError:
                return False
        if ioc_type == 'url':
            return v.startswith('http://') or v.startswith('https://')
        if ioc_type == 'domain':
            return '.' in v and len(v) > 3
        if ioc_type.startswith('hash_'):
            return len(value) >= 32
        return True

    def deduplicate_and_save(self, items: list[dict]) -> dict:
        """去重并入库，返回统计"""
        seen = set()  # 批次内去重
        for item in items:
            normalized = self.normalize(item)
            ioc_type = normalized["ioc_type"]
            ioc_value = normalized["ioc_value"]

            if not self._is_valid_ioc(ioc_type, ioc_value):
                continue

            self.stats["fetched"] += 1
            key = (ioc_type, ioc_value)

            if key in seen:
                self.stats["duplicate"] += 1
                continue
            seen.add(key)

            existing = (self.db.query(Alert)
                        .filter(Alert.ioc_type == ioc_type, Alert.ioc_value == ioc_value)
                        .first())

            if existing:
                existing.last_seen = datetime.now(timezone.utc)
                existing.source_count = (existing.source_count or 1) + 1
                existing.raw_data = normalized["raw_data"]
                self.stats["duplicate"] += 1
            else:
                alert = Alert(
                    ioc_type=ioc_type,
                    ioc_value=ioc_value,
                    event_type=normalized["event_type"],
                    risk_level=normalized["risk_level"],
                    threat_score=calculate_threat_score(
                        source_reliability=normalized["source_reliability"],
                        risk_level=normalized["risk_level"],
                        source_count=1,
                    ),
                    source=normalized["source"],
                    source_reliability=normalized["source_reliability"],
                    description=normalized["description"],
                    tags=normalized["tags"],
                    raw_data=normalized["raw_data"],
                    first_seen=datetime.now(timezone.utc),
                    last_seen=datetime.now(timezone.utc),
                )
                self.db.add(alert)
                self.stats["new"] += 1

        self.db.commit()
        return self.stats

    def run(self) -> dict:
        """执行完整爬取流程"""
        log = CrawlLog(source_name=self.source_name, status='running')
        self.db.add(log)
        self.db.commit()

        try:
            items = self.fetch()
            stats = self.deduplicate_and_save(items)
            log.status = 'success'
            log.iocs_fetched = stats["fetched"]
            log.iocs_new = stats["new"]
            log.iocs_duplicate = stats["duplicate"]
            log.end_time = datetime.now(timezone.utc)
            self.db.commit()
            logger.info(f"[{self.source_name}] 采集完成: {stats}")
            return {**stats, "source": self.source_name, "success": True}
        except Exception as e:
            self.db.rollback()
            log.status = 'failed'
            log.error_message = str(e)[:500]
            log.end_time = datetime.now(timezone.utc)
            self.db.commit()
            logger.error(f"[{self.source_name}] 采集失败: {e}")
            return {"source": self.source_name, "success": False, "error": str(e)}
