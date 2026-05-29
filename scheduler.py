"""定时调度模块 - 控制监控只在指定时间段运行"""

import time
from datetime import datetime


class TimeScheduler:
    def __init__(self, start_hour, start_minute, end_hour, end_minute):
        self.start_hour = start_hour
        self.start_minute = start_minute
        self.end_hour = end_hour
        self.end_minute = end_minute

    def is_in_schedule(self):
        """检查当前时间是否在监控时段内"""
        now = datetime.now()
        start = now.replace(hour=self.start_hour, minute=self.start_minute, second=0)
        end = now.replace(hour=self.end_hour, minute=self.end_minute, second=0)
        return start <= now < end

    def seconds_until_next_start(self):
        """计算距离下一个监控开始还有多少秒"""
        now = datetime.now()
        start = now.replace(hour=self.start_hour, minute=self.start_minute, second=0, microsecond=0)

        if now < start:
            # 今天的还没开始
            return (start - now).total_seconds()
        else:
            # 今天的已过，等明天的
            from datetime import timedelta
            start = start + timedelta(days=1)
            return (start - now).total_seconds()

    def wait_for_schedule(self):
        """等待到监控时段，每分钟打印一次等待状态"""
        while not self.is_in_schedule():
            wait_secs = self.seconds_until_next_start()
            hours = int(wait_secs // 3600)
            minutes = int((wait_secs % 3600) // 60)
            print(f"\r⏰ 当前不在监控时段（{self.start_hour}:{self.start_minute:02d}-"
                  f"{self.end_hour}:{self.end_minute:02d}），"
                  f"还需等待 {hours}小时{minutes}分钟...", end="", flush=True)
            time.sleep(60)
        print()
