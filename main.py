"""主程序 - 实验室视觉监测系统"""

import os
import sys
import time
import cv2
import logging

from config import (
    CAMERA_URL, START_HOUR, START_MINUTE, END_HOUR, END_MINUTE,
    MOTION_THRESHOLD, AREA_RATIO_THRESHOLD, CONSECUTIVE_FRAMES,
    COOLDOWN_SECONDS, SERVERCHAN_KEY, SAVE_SNAPSHOT, SNAPSHOT_DIR, LOG_FILE
)
from camera import Camera
from detector import MotionDetector
from notifier import send_alert
from scheduler import TimeScheduler
from gallery import start_gallery_server

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def save_snapshot(frame, snapshot_dir):
    """保存截图，返回文件路径"""
    os.makedirs(snapshot_dir, exist_ok=True)
    filename = time.strftime("%Y%m%d_%H%M%S") + ".jpg"
    filepath = os.path.join(snapshot_dir, filename)
    cv2.imwrite(filepath, frame)
    logger.info(f"截图已保存: {filepath}")
    return filepath


def main():
    logger.info("=" * 50)
    logger.info("实验室视觉监测系统启动")
    logger.info(f"监控时段: {START_HOUR}:{START_MINUTE:02d} - {END_HOUR}:{END_MINUTE:02d}")
    logger.info(f"摄像头地址: {CAMERA_URL}")
    logger.info("=" * 50)

    # 启动截图浏览服务（手机可访问）
    start_gallery_server()

    # 创建各模块
    scheduler = TimeScheduler(START_HOUR, START_MINUTE, END_HOUR, END_MINUTE)
    camera = Camera(CAMERA_URL)
    detector = MotionDetector(
        threshold=MOTION_THRESHOLD,
        area_ratio_threshold=AREA_RATIO_THRESHOLD,
        consecutive_frames=CONSECUTIVE_FRAMES,
        cooldown_seconds=COOLDOWN_SECONDS
    )

    # 主循环
    while True:
        # 等待进入监控时段
        scheduler.wait_for_schedule()
        logger.info("进入监控时段，开始监控...")

        # 连接摄像头
        if not camera.connect():
            logger.error("摄像头连接失败，30秒后重试...")
            time.sleep(30)
            continue

        # 监控循环
        while scheduler.is_in_schedule():
            ret, gray_frame = camera.read_frame()
            if not ret:
                logger.warning("读取帧失败，尝试重新连接...")
                camera.release()
                time.sleep(5)
                if not camera.connect():
                    break
                continue

            # 检测运动
            if detector.detect(gray_frame):
                logger.warning("⚠️ 检测到异常运动！正在发送预警...")

                # 保存截图
                snapshot_path = None
                if SAVE_SNAPSHOT:
                    ret_color, color_frame = camera.read_color_frame()
                    if ret_color:
                        snapshot_path = save_snapshot(color_frame, SNAPSHOT_DIR)

                # 发送微信通知
                send_alert(SERVERCHAN_KEY, snapshot_path)

            # 控制帧率，降低 CPU 占用
            time.sleep(0.1)

        # 监控时段结束
        camera.release()
        logger.info("监控时段结束，等待下一个时段...")

        # 等待到下一个监控时段
        scheduler.wait_for_schedule()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("用户手动停止监控")
        print("\n监控已停止。")
        sys.exit(0)
