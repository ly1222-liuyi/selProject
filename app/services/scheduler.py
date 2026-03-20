"""
定时调度服务
需求: 4.1, 4.2, 4.3, 4.5

提供定时任务调度功能，支持预设周期和自定义cron表达式
"""

from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any
import re


# 东八区时区 (UTC+8)
CHINA_TIMEZONE = timezone(timedelta(hours=8))


def get_china_now():
    """获取中国时间（东八区 UTC+8）"""
    return datetime.now(CHINA_TIMEZONE).replace(tzinfo=None)


class SchedulerService:
    """
    定时调度服务
    
    支持:
    - 预设周期（每小时、每天、每周、每月）
    - 自定义cron表达式
    - 计算下次执行时间
    """
    
    # 预设周期对应的cron表达式
    PRESET_CRON: Dict[str, str] = {
        'hourly': '0 * * * *',      # 每小时整点
        'daily': '0 0 * * *',       # 每天0点
        'weekly': '0 0 * * 0',      # 每周日0点
        'monthly': '0 0 1 * *',     # 每月1号0点
    }
    
    # 预设周期的中文描述
    PRESET_LABELS: Dict[str, str] = {
        'hourly': '每小时',
        'daily': '每天',
        'weekly': '每周',
        'monthly': '每月',
    }
    
    @classmethod
    def get_cron_expression(cls, preset: Optional[str] = None, custom: Optional[str] = None) -> Optional[str]:
        """
        获取cron表达式
        
        Args:
            preset: 预设周期名称（hourly, daily, weekly, monthly）
            custom: 自定义cron表达式
            
        Returns:
            cron表达式，如果都为空则返回None
        """
        if custom:
            return custom.strip()
        if preset and preset in cls.PRESET_CRON:
            return cls.PRESET_CRON[preset]
        return None
    
    @classmethod
    def get_preset_label(cls, preset: str) -> str:
        """
        获取预设周期的中文标签
        
        Args:
            preset: 预设周期名称
            
        Returns:
            中文标签
        """
        return cls.PRESET_LABELS.get(preset, preset)
    
    @classmethod
    def calculate_next_run(cls, cron_expression: str, base_time: Optional[datetime] = None) -> Optional[datetime]:
        """
        计算下次执行时间
        
        Args:
            cron_expression: cron表达式
            base_time: 基准时间，默认为当前时间
            
        Returns:
            下次执行时间，如果无法计算则返回None
        """
        if not cron_expression:
            return None
        
        try:
            from croniter import croniter
            base = base_time or get_china_now()
            cron = croniter(cron_expression, base)
            return cron.get_next(datetime)
        except Exception:
            # 如果croniter不可用，使用简单的计算方法
            return cls._simple_next_run(cron_expression, base_time)
    
    @classmethod
    def _simple_next_run(cls, cron_expression: str, base_time: Optional[datetime] = None) -> Optional[datetime]:
        """
        简单的下次执行时间计算（不依赖croniter）
        
        仅支持预设的cron表达式
        """
        base = base_time or get_china_now()
        
        # 每小时
        if cron_expression == '0 * * * *':
            next_hour = base.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
            return next_hour
        
        # 每天
        if cron_expression == '0 0 * * *':
            next_day = base.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
            return next_day
        
        # 每周（周日）
        if cron_expression == '0 0 * * 0':
            days_until_sunday = (6 - base.weekday()) % 7
            if days_until_sunday == 0 and base.hour >= 0:
                days_until_sunday = 7
            next_sunday = base.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=days_until_sunday)
            return next_sunday
        
        # 每月
        if cron_expression == '0 0 1 * *':
            if base.month == 12:
                next_month = base.replace(year=base.year + 1, month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
            else:
                next_month = base.replace(month=base.month + 1, day=1, hour=0, minute=0, second=0, microsecond=0)
            return next_month
        
        return None
    
    @classmethod
    def validate_cron(cls, expression: str) -> bool:
        """
        验证cron表达式是否有效
        
        Args:
            expression: cron表达式
            
        Returns:
            True表示有效
        """
        if not expression:
            return False
        
        expression = expression.strip()
        
        # 基本格式检查：5个字段，用空格分隔
        parts = expression.split()
        if len(parts) != 5:
            return False
        
        # 尝试使用croniter验证
        try:
            from croniter import croniter
            croniter(expression)
            return True
        except Exception:
            pass
        
        # 简单的格式验证
        return cls._simple_validate_cron(expression)
    
    @classmethod
    def _simple_validate_cron(cls, expression: str) -> bool:
        """
        简单的cron表达式验证（不依赖croniter）
        """
        parts = expression.split()
        if len(parts) != 5:
            return False
        
        # 定义每个字段的有效范围
        ranges = [
            (0, 59),   # 分钟
            (0, 23),   # 小时
            (1, 31),   # 日
            (1, 12),   # 月
            (0, 7),    # 星期（0和7都表示周日）
        ]
        
        for i, part in enumerate(parts):
            if not cls._validate_cron_field(part, ranges[i][0], ranges[i][1]):
                return False
        
        return True
    
    @classmethod
    def _validate_cron_field(cls, field: str, min_val: int, max_val: int) -> bool:
        """
        验证单个cron字段
        """
        # 通配符
        if field == '*':
            return True
        
        # 步长 */n
        if field.startswith('*/'):
            try:
                step = int(field[2:])
                return 1 <= step <= max_val
            except ValueError:
                return False
        
        # 范围 n-m
        if '-' in field:
            try:
                parts = field.split('-')
                if len(parts) != 2:
                    return False
                start, end = int(parts[0]), int(parts[1])
                return min_val <= start <= max_val and min_val <= end <= max_val
            except ValueError:
                return False
        
        # 列表 n,m,o
        if ',' in field:
            try:
                values = [int(v) for v in field.split(',')]
                return all(min_val <= v <= max_val for v in values)
            except ValueError:
                return False
        
        # 单个数字
        try:
            value = int(field)
            return min_val <= value <= max_val
        except ValueError:
            return False
    
    @classmethod
    def describe_cron(cls, expression: str) -> str:
        """
        获取cron表达式的人类可读描述
        
        Args:
            expression: cron表达式
            
        Returns:
            人类可读的描述
        """
        if not expression:
            return "未设置"
        
        # 检查是否是预设表达式
        for preset, cron in cls.PRESET_CRON.items():
            if expression == cron:
                return cls.PRESET_LABELS[preset]
        
        # 返回原始表达式
        return f"自定义: {expression}"
    
    @classmethod
    def get_all_presets(cls) -> Dict[str, Dict[str, str]]:
        """
        获取所有预设周期
        
        Returns:
            预设周期字典，包含cron表达式和标签
        """
        return {
            preset: {
                'cron': cron,
                'label': cls.PRESET_LABELS[preset]
            }
            for preset, cron in cls.PRESET_CRON.items()
        }
