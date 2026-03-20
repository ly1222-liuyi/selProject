"""
定时调度服务属性测试
Property 4: Cron表达式解析正确性
Validates: Requirements 4.2, 4.3, 4.5

测试定时调度服务的正确性，包括预设周期转换和下次执行时间计算
"""

import pytest
from datetime import datetime, timedelta
from hypothesis import given, strategies as st, settings, assume

from app.services.scheduler import SchedulerService, get_china_now


class TestSchedulerProperty:
    """定时调度属性测试"""
    
    def test_preset_cron_expressions(self):
        """
        Property 4.2: 预设周期转换
        All preset schedules should have valid cron expressions
        """
        presets = ['hourly', 'daily', 'weekly', 'monthly']
        
        for preset in presets:
            cron = SchedulerService.get_cron_expression(preset=preset)
            assert cron is not None, f"Preset {preset} should have a cron expression"
            assert SchedulerService.validate_cron(cron), f"Preset {preset} cron should be valid"
    
    def test_custom_cron_passthrough(self):
        """
        Property 4.3: 自定义cron表达式
        Custom cron expressions should be passed through unchanged
        """
        custom_crons = [
            '0 0 * * *',
            '30 8 * * 1-5',
            '0 */2 * * *',
            '0 0 1,15 * *',
        ]
        
        for custom in custom_crons:
            result = SchedulerService.get_cron_expression(custom=custom)
            assert result == custom, f"Custom cron should be returned unchanged"
    
    def test_custom_takes_precedence(self):
        """
        Property: 自定义cron优先于预设
        If both preset and custom are provided, custom takes precedence
        """
        custom = '30 12 * * *'
        result = SchedulerService.get_cron_expression(preset='hourly', custom=custom)
        assert result == custom
    
    @given(preset=st.sampled_from(['hourly', 'daily', 'weekly', 'monthly']))
    @settings(max_examples=20)
    def test_next_run_is_in_future(self, preset: str):
        """
        Property 4.5: 下次执行时间在未来
        For any valid cron expression, next run time should be after current time
        """
        cron = SchedulerService.get_cron_expression(preset=preset)
        now = get_china_now()
        next_run = SchedulerService.calculate_next_run(cron, now)
        
        assert next_run is not None, f"Should calculate next run for {preset}"
        assert next_run > now, f"Next run should be in the future for {preset}"
    
    def test_hourly_next_run(self):
        """
        Property: 每小时执行时间计算
        Hourly schedule should run at the next hour
        """
        cron = SchedulerService.get_cron_expression(preset='hourly')
        base = datetime(2025, 1, 1, 10, 30, 0)  # 10:30
        next_run = SchedulerService.calculate_next_run(cron, base)
        
        assert next_run is not None
        assert next_run.hour == 11  # 下一个整点
        assert next_run.minute == 0
    
    def test_daily_next_run(self):
        """
        Property: 每天执行时间计算
        Daily schedule should run at midnight next day
        """
        cron = SchedulerService.get_cron_expression(preset='daily')
        base = datetime(2025, 1, 1, 10, 30, 0)
        next_run = SchedulerService.calculate_next_run(cron, base)
        
        assert next_run is not None
        assert next_run.day == 2  # 下一天
        assert next_run.hour == 0
        assert next_run.minute == 0
    
    def test_monthly_next_run(self):
        """
        Property: 每月执行时间计算
        Monthly schedule should run on the 1st of next month
        """
        cron = SchedulerService.get_cron_expression(preset='monthly')
        base = datetime(2025, 1, 15, 10, 30, 0)
        next_run = SchedulerService.calculate_next_run(cron, base)
        
        assert next_run is not None
        assert next_run.month == 2  # 下个月
        assert next_run.day == 1
    
    def test_monthly_year_rollover(self):
        """
        Property: 跨年月份计算
        Monthly schedule should handle year rollover correctly
        """
        cron = SchedulerService.get_cron_expression(preset='monthly')
        base = datetime(2025, 12, 15, 10, 30, 0)
        next_run = SchedulerService.calculate_next_run(cron, base)
        
        assert next_run is not None
        assert next_run.year == 2026
        assert next_run.month == 1
        assert next_run.day == 1
    
    def test_validate_cron_valid_expressions(self):
        """
        Property: 有效cron表达式验证
        Valid cron expressions should pass validation
        """
        valid_crons = [
            '0 * * * *',
            '0 0 * * *',
            '30 8 * * 1-5',
            '0 */2 * * *',
            '0 0 1,15 * *',
            '0 0 * * 0',
            '*/15 * * * *',
        ]
        
        for cron in valid_crons:
            assert SchedulerService.validate_cron(cron), f"'{cron}' should be valid"
    
    def test_validate_cron_invalid_expressions(self):
        """
        Property: 无效cron表达式验证
        Invalid cron expressions should fail validation
        """
        invalid_crons = [
            '',
            '* * *',  # 只有3个字段
            '60 * * * *',  # 分钟超出范围
            '* 25 * * *',  # 小时超出范围
            '* * 32 * *',  # 日期超出范围
            '* * * 13 *',  # 月份超出范围
            'invalid',
        ]
        
        for cron in invalid_crons:
            assert not SchedulerService.validate_cron(cron), f"'{cron}' should be invalid"
    
    def test_describe_cron_presets(self):
        """
        Property: 预设cron描述
        Preset cron expressions should have Chinese descriptions
        """
        assert SchedulerService.describe_cron('0 * * * *') == '每小时'
        assert SchedulerService.describe_cron('0 0 * * *') == '每天'
        assert SchedulerService.describe_cron('0 0 * * 0') == '每周'
        assert SchedulerService.describe_cron('0 0 1 * *') == '每月'
    
    def test_describe_cron_custom(self):
        """
        Property: 自定义cron描述
        Custom cron expressions should show as custom
        """
        result = SchedulerService.describe_cron('30 8 * * 1-5')
        assert '自定义' in result
        assert '30 8 * * 1-5' in result
    
    def test_describe_cron_empty(self):
        """
        Property: 空cron描述
        Empty cron should show as not set
        """
        assert SchedulerService.describe_cron('') == '未设置'
        assert SchedulerService.describe_cron(None) == '未设置'
    
    def test_get_all_presets(self):
        """
        Property: 获取所有预设
        Should return all preset schedules with cron and label
        """
        presets = SchedulerService.get_all_presets()
        
        assert 'hourly' in presets
        assert 'daily' in presets
        assert 'weekly' in presets
        assert 'monthly' in presets
        
        for preset, info in presets.items():
            assert 'cron' in info
            assert 'label' in info
            assert SchedulerService.validate_cron(info['cron'])
    
    @given(
        minute=st.integers(min_value=0, max_value=59),
        hour=st.integers(min_value=0, max_value=23)
    )
    @settings(max_examples=50)
    def test_validate_cron_field_ranges(self, minute: int, hour: int):
        """
        Property: cron字段范围验证
        Valid field values should pass validation
        """
        cron = f"{minute} {hour} * * *"
        assert SchedulerService.validate_cron(cron), f"'{cron}' should be valid"
    
    def test_empty_cron_returns_none(self):
        """
        Property: 空cron返回None
        Empty or None cron should return None for next run
        """
        assert SchedulerService.calculate_next_run('') is None
        assert SchedulerService.calculate_next_run(None) is None
    
    def test_get_cron_expression_none(self):
        """
        Property: 无参数返回None
        If no preset or custom provided, should return None
        """
        assert SchedulerService.get_cron_expression() is None
        assert SchedulerService.get_cron_expression(preset='invalid') is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
