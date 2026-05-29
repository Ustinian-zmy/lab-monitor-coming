"""通知模块 - 通过 Server酱 发送微信通知，支持截图上传（多图床备用）"""

import urllib.request
import urllib.parse
import json
import logging
import time
import uuid
import base64

logger = logging.getLogger(__name__)


def upload_image(image_path):
    """
    依次尝试多个图床上传图片，返回图片在线 URL，全部失败返回 None。
    """
    uploaders = [
        ("路过图床", _upload_imgchr),
        ("SM.MS(国内)", _upload_smms),
        ("GitHub Issues", _upload_github),
    ]

    for name, func in uploaders:
        try:
            url = func(image_path)
            if url:
                logger.info(f"[{name}] 截图上传成功: {url}")
                return url
        except Exception as e:
            logger.warning(f"[{name}] 上传失败: {e}")

    logger.error("所有图床均上传失败")
    return None


def _upload_imgchr(image_path):
    """路过图床 (imgchr.com) - 国内图床，免费匿名上传"""
    url = "https://imgchr.com/api/1/upload"
    boundary = uuid.uuid4().hex

    with open(image_path, "rb") as f:
        image_data = f.read()

    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="source"\r\n\r\n'
        f"{base64.b64encode(image_data).decode()}\r\n"
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="type"\r\n\r\n'
        f"base64\r\n"
        f"--{boundary}--\r\n"
    ).encode("utf-8")

    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    with urllib.request.urlopen(req, timeout=15) as resp:
        result = json.loads(resp.read().decode("utf-8"))
        if result.get("status_code") == 200:
            return result["image"]["url"]
        raise Exception(result.get("error", {}).get("message", "未知错误"))


def _upload_smms(image_path):
    """SM.MS 图床（国内可访问的域名）"""
    url = "https://sm.ms/api/v2/upload"
    boundary = uuid.uuid4().hex

    with open(image_path, "rb") as f:
        image_data = f.read()

    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="smfile"; filename="snapshot.jpg"\r\n'
        f"Content-Type: image/jpeg\r\n\r\n"
    ).encode("utf-8") + image_data + f"\r\n--{boundary}--\r\n".encode("utf-8")

    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    req.add_header("User-Agent", "Mozilla/5.0")
    with urllib.request.urlopen(req, timeout=15) as resp:
        result = json.loads(resp.read().decode("utf-8"))
        if result.get("success"):
            return result["data"]["url"]
        elif result.get("code") == "image_repeated":
            return result["images"]
        raise Exception(result.get("message", "未知错误"))


def _upload_github(image_path):
    """通过 GitHub Gist 上传 base64 图片（创建公开 gist）"""
    with open(image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode()

    payload = json.dumps({
        "description": "monitoring snapshot",
        "public": True,
        "files": {
            "snapshot.jpg": {
                "content": f"data:image/jpeg;base64,{image_data}"
            }
        }
    }).encode("utf-8")

    req = urllib.request.Request(
        "https://api.github.com/gists",
        data=payload,
        method="POST"
    )
    req.add_header("Content-Type", "application/json")
    req.add_header("User-Agent", "Mozilla/5.0")
    with urllib.request.urlopen(req, timeout=15) as resp:
        result = json.loads(resp.read().decode("utf-8"))
        # 返回 gist 中的 raw 图片链接
        for f in result.get("files", {}).values():
            raw_url = f.get("raw_url")
            if raw_url:
                return raw_url
    raise Exception("无法获取图片链接")


def send_wechat(title, content, serverchan_key):
    """通过 Server酱 发送微信通知"""
    if serverchan_key == "你的SendKey填这里":
        logger.warning("Server酱 SendKey 未配置，跳过微信通知")
        return False

    url = f"https://sctapi.ftqq.com/{serverchan_key}.send"
    data = urllib.parse.urlencode({
        "title": title,
        "desp": content,
    }).encode("utf-8")

    try:
        req = urllib.request.Request(url, data=data, method="POST")
        req.add_header("Content-Type", "application/x-www-form-urlencoded")
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            if result.get("code") == 0:
                logger.info("微信通知发送成功")
                return True
            else:
                logger.error(f"微信通知发送失败: {result}")
                return False
    except Exception as e:
        logger.error(f"发送微信通知时出错: {e}")
        return False


def send_alert(serverchan_key, snapshot_path=None):
    """发送预警消息，附带截图"""
    now = time.strftime("%Y-%m-%d %H:%M:%S")
    title = "⚠️ 实验室异常预警"
    content = f"**检测时间**: {now}\n\n"
    content += "在监控时段内检测到异常运动，请及时查看！\n"

    if snapshot_path:
        image_url = upload_image(snapshot_path)
        if image_url:
            content += f"\n\n**现场截图：**\n\n![截图]({image_url})"
        else:
            content += f"\n\n截图已保存在电脑本地: `{snapshot_path}`（图床上传失败，可到实验室查看）"

    return send_wechat(title, content, serverchan_key)
