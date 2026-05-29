"""摄像头模块 - 连接手机 IP Webcam 获取视频流"""

import cv2
import time
import logging

logger = logging.getLogger(__name__)


class Camera:
    def __init__(self, url):
        self.url = url
        self.cap = None

    def connect(self):
        """连接摄像头"""
        logger.info(f"正在连接摄像头: {self.url}")
        self.cap = cv2.VideoCapture(self.url)
        if not self.cap.isOpened():
            logger.error("无法连接摄像头，请检查：")
            if isinstance(self.url, int):
                logger.error("1. 电脑是否有内置或外接摄像头")
                logger.error("2. 摄像头是否被其他程序占用")
                logger.error("3. 在 设置 > 隐私 > 摄像头 中是否允许应用访问")
            else:
                logger.error("1. 手机是否打开了 IP Webcam 并启动了服务器")
                logger.error("2. 手机和电脑是否在同一 WiFi 下")
                logger.error("3. config.py 里的 CAMERA_URL 地址是否正确")
            return False
        logger.info("摄像头连接成功")
        return True

    def read_frame(self):
        """读取一帧画面，返回 (成功标志, 灰度帧)"""
        if self.cap is None or not self.cap.isOpened():
            return False, None
        ret, frame = self.cap.read()
        if not ret:
            return False, None
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)
        return True, gray

    def read_color_frame(self):
        """读取一帧彩色画面（用于保存截图）"""
        if self.cap is None or not self.cap.isOpened():
            return False, None
        return self.cap.read()

    def release(self):
        """释放摄像头"""
        if self.cap:
            self.cap.release()
            self.cap = None
            logger.info("摄像头已断开")
