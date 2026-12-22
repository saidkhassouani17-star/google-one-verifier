"""跨平台 Chrome / Chromium 可执行文件定位（不依赖 DrissionPage）"""
import os
import platform
import shutil
from typing import List, Optional

_WINDOWS_CANDIDATES: List[str] = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expanduser(r"~\AppData\Local\Google\Chrome\Application\chrome.exe"),
]

_MAC_CANDIDATES: List[str] = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]

_LINUX_NAMES: List[str] = [
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "chrome",
    "brave-browser",
    "microsoft-edge",
    "microsoft-edge-stable",
]

_LINUX_CANDIDATES: List[str] = [
    "/opt/google/chrome/chrome",
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    "/snap/bin/chromium",
]


def find_chrome() -> Optional[str]:
    """按优先级返回可执行的 Chrome/Chromium 路径，找不到返回 None。

    可用环境变量 CHROME_PATH 手动指定。
    """
    env_path = (os.getenv("CHROME_PATH") or "").strip().strip('"')
    if env_path and os.path.isfile(env_path):
        return env_path

    system = platform.system()

    if system == "Windows":
        for path in _WINDOWS_CANDIDATES:
            if os.path.isfile(path):
                return path
        for name in ("chrome.exe", "chromium.exe", "msedge.exe"):
            found = shutil.which(name)
            if found:
                return found
        return None

    if system == "Darwin":
        for path in _MAC_CANDIDATES:
            if os.path.isfile(path):
                return path
        return None

    # Linux / 其它类 Unix
    for name in _LINUX_NAMES:
        found = shutil.which(name)
        if found:
            return found
    for path in _LINUX_CANDIDATES:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return None


def chrome_hint() -> str:
    """找不到浏览器时给用户看的中文安装提示"""
    system = platform.system()
    if system == "Windows":
        return (
            "未找到 Chrome。请安装 Google Chrome，"
            "或设置环境变量 CHROME_PATH 指向 chrome.exe。"
        )
    if system == "Darwin":
        return "未找到 Chrome。请安装 Google Chrome，或设置 CHROME_PATH。"
    return (
        "未找到 Chrome / Chromium。请先安装其一：\n"
        "  Debian/Ubuntu:\n"
        "    wget -q https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb\n"
        "    sudo apt install -y ./google-chrome-stable_current_amd64.deb\n"
        "  或：sudo apt install -y chromium\n"
        "  也可以设置环境变量 CHROME_PATH=/path/to/chrome"
    )
