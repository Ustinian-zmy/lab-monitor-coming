# 实验室视觉监测系统

基于 OpenCV 的简易视觉监测系统，检测到异常运动后通过微信（Server酱）发送预警通知。

## 功能

- 基于电脑摄像头的实时监控
- 帧差法运动检测，可调节灵敏度
- 检测到运动自动截图并上传图床
- 通过 Server酱 推送微信通知（含截图）
- 可设定监控时间段（默认 8:00-11:00）
- 非监控时段自动休眠，无需手动开关

## 环境要求

- Python 3.7+
- 电脑摄像头（内置或外接均可）

## 安装

```bash
git clone https://github.com/你的用户名/仓库名.git
cd 仓库名
pip install -r requirements.txt
```

## 配置

编辑 `config.py`：

1. **CAMERA_URL** — 摄像头地址，默认 `0`（电脑内置摄像头）
2. **SERVERCHAN_KEY** — Server酱 SendKey，到 [sct.ftqq.com](https://sct.ftqq.com/) 注册获取
3. **START_HOUR / END_HOUR** — 监控时间段
4. **MOTION_THRESHOLD** — 运动检测灵敏度（越小越灵敏）
5. **CONSECUTIVE_FRAMES** — 连续多少帧运动才报警（越大越不容易误报）

## 运行

```bash
python main.py
```

程序会自动在设定时间段内运行监控，其余时间休眠。按 `Ctrl+C` 停止。

## 项目结构

```
├── config.py          # 配置文件
├── camera.py          # 摄像头连接模块
├── detector.py        # 运动检测模块
├── notifier.py        # 微信通知模块（含图床上传）
├── scheduler.py       # 定时调度模块
├── gallery.py         # 内网截图浏览服务
├── main.py            # 主程序入口
└── requirements.txt   # Python 依赖
```

## 通知方式

使用 [Server酱](https://sct.ftqq.com/)，用微信扫码登录后获取 SendKey，关注"方糖"公众号即可收到推送。

截图会自动上传到图床（路过图床 / SM.MS / GitHub Gist），直接在微信通知中查看。

## 许可证

MIT License
