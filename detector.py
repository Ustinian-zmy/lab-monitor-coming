"""运动检测模块"""

import cv2
import time
import logging

logger = logging.getLogger(__name__)


class MotionDetector:
    def __init__(self, threshold, area_ratio_threshold, consecutive_frames, cooldown_seconds):
        self.threshold = threshold
        self.area_ratio_threshold = area_ratio_threshold
        self.consecutive_frames = consecutive_frames
        self.cooldown_seconds = cooldown_seconds

        self.prev_frame = None
        self.motion_count = 0          # 连续运动帧计数
        self.last_alert_time = 0       # 上次报警时间
        self.alert_triggered = False   # 当前运动是否已触发过报警

    def detect(self, gray_frame):
        """
        检测当前帧是否有运动。
        返回: True=触发报警, False=未触发
        """
        if self.prev_frame is None:
            self.prev_frame = gray_frame
            return False

        # 计算帧差
        frame_delta = cv2.absdiff(self.prev_frame, gray_frame)
        self.prev_frame = gray_frame

        # 二值化
        _, thresh = cv2.threshold(frame_delta, self.threshold, 255, cv2.THRESH_BINARY)
        thresh = cv2.dilate(thresh, None, iterations=2)

        # 计算变化面积比例
        changed_pixels = cv2.countNonZero(thresh)
        total_pixels = gray_frame.shape[0] * gray_frame.shape[1]
        ratio = changed_pixels / total_pixels

        if ratio > self.area_ratio_threshold:
            self.motion_count += 1
            if self.motion_count >= self.consecutive_frames and not self.alert_triggered:
                # 检查冷却时间
                now = time.time()
                if now - self.last_alert_time > self.cooldown_seconds:
                    self.last_alert_time = now
                    self.alert_triggered = True
                    logger.info(f"检测到运动！变化比例: {ratio:.4f}")
                    return True
        else:
            # 没有运动，重置计数
            self.motion_count = 0
            self.alert_triggered = False

        return False
