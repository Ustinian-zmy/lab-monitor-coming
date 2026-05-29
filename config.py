"""配置文件"""

# ===== 摄像头配置 =====
# 使用电脑自带摄像头，填 0 即可
# 如果有多个摄像头或用手机 IP Webcam，改成对应的地址
# 例如: "http://192.168.1.100:8080/video"
CAMERA_URL = 0

# ===== 时间配置 =====
# 监控时间段（24小时制）
START_HOUR = 8   # 开始时间：8点
START_MINUTE = 0
END_HOUR = 11    # 结束时间：10点
END_MINUTE = 0

# ===== 检测配置 =====
# 运动检测灵敏度（值越小越灵敏，误报越多）
# 相邻帧像素差异超过这个值就认为有变化
MOTION_THRESHOLD = 50

# 检测到运动后，变化面积占画面比例超过这个值才报警
# 避免小面积干扰（如飞虫、光线闪烁）导致误报
AREA_RATIO_THRESHOLD = 0.005  # 0.5% 的画面面积

# 连续检测到多少帧运动才触发报警（防止单帧误报）
CONSECUTIVE_FRAMES = 5

# 报警后的冷却时间（秒），冷却期间不会重复报警
COOLDOWN_SECONDS = 60

# ===== Server酱 配置（微信通知） =====
# 1. 打开 https://sct.ftqq.com/ 用微信号登录
# 2. 登录后会看到一个 SendKey，复制填到下面
# 3. 在微信里关注 "方糖" 公众号，就能收到推送消息
SERVERCHAN_KEY = "你的SendKey填这里"

# ===== 其他配置 =====
# 是否保存检测到运动时的截图
SAVE_SNAPSHOT = True
SNAPSHOT_DIR = "snapshots"

# 日志文件
LOG_FILE = "monitoring.log"
