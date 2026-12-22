"""跨平台 DrissionPage 浏览器启动参数（Windows / Linux / macOS 通用）

解决问题：
1. 硬编码 Windows 的 chrome.exe 路径 → 自动定位各平台浏览器
2. 固定端口 9333 冲突 → 默认自动分配空闲端口
3. 多个任务共用一个 user-data-dir 导致 "Failed to create ... File exists (17)"
   / SingletonLock 崩溃 → 每次运行使用独立临时配置目录
4. 服务器无桌面环境时 headless(False) 直接失败 → 自动判断是否需要无头模式
5. Linux 下 root 运行 Chrome 需要 --no-sandbox
"""
import os
import platform
import shutil
import time
from typing import Optional, Tuple

from DrissionPage import ChromiumOptions

from one.chrome_path import find_chrome, chrome_hint

PROFILE_ROOT = "dp_user_data"
MAX_PROFILES = 5


def _flag(name: str, default: bool) -> bool:
    raw = (os.getenv(name) or "").strip().lower()
    if raw in ("1", "true", "yes", "on"):
        return True
    if raw in ("0", "false", "no", "off"):
        return False
    return default


def _safe(fn, *args, **kwargs):
    """兼容不同 DrissionPage 版本，方法不存在时静默跳过"""
    try:
        return fn(*args, **kwargs)
    except Exception:
        return None


def _new_profile_dir() -> str:
    """每次运行一个全新的配置目录，避免锁冲突"""
    root = os.path.abspath(PROFILE_ROOT)
    os.makedirs(root, exist_ok=True)

    # 清理旧目录，只保留最近几次
    try:
        entries = sorted(
            (os.path.join(root, d) for d in os.listdir(root)),
            key=lambda p: os.path.getmtime(p) if os.path.exists(p) else 0,
            reverse=True,
        )
        for old in entries[MAX_PROFILES:]:
            shutil.rmtree(old, ignore_errors=True)
    except Exception:
        pass

    path = os.path.join(root, f"run_{time.strftime('%Y%m%d_%H%M%S')}_{os.getpid()}")
    os.makedirs(path, exist_ok=True)
    return path


def build_options(
    proxy_url: Optional[str] = None,
    headless: Optional[bool] = None,
    port: Optional[int] = None,
) -> Tuple[ChromiumOptions, dict]:
    """构造可直接交给 ChromiumPage 的 ChromiumOptions

    Returns:
        (ChromiumOptions, info)  info 里是可打印的环境信息
    """
    system = platform.system()
    has_display = bool(os.getenv("DISPLAY")) or bool(os.getenv("WAYLAND_DISPLAY"))
    is_windows = system == "Windows"
    is_mac = system == "Darwin"

    chrome_path = find_chrome()
    if not chrome_path:
        raise RuntimeError(chrome_hint())

    # 无头模式：显式指定 > 环境变量 HEADLESS > 有桌面就窗口、没桌面就无头
    if headless is None:
        headless = _flag("HEADLESS", not (has_display or is_windows or is_mac))

    co = ChromiumOptions()

    _safe(co.set_browser_path, chrome_path)

    # 端口：指定 > 环境变量 BROWSER_PORT > 自动空闲端口
    env_port = (os.getenv("BROWSER_PORT") or "").strip()
    real_port = port or (int(env_port) if env_port.isdigit() else None)
    if real_port:
        _safe(co.set_local_port, real_port)
    else:
        _safe(co.auto_port, True)

    profile_dir = _new_profile_dir()
    _safe(co.set_user_data_path, profile_dir)

    if headless:
        _safe(co.headless, True)

    # 通用启动参数
    for arg in (
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-blink-features=AutomationControlled",
        "--disable-background-networking",
        "--window-size=1440,1000",
        "--lang=en-US",
    ):
        _safe(co.set_argument, arg)

    # Linux 专用（服务器 / 容器 / root 用户必需）
    if system == "Linux":
        for arg in (
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--disable-gpu",
            "--disable-software-rasterizer",
        ):
            _safe(co.set_argument, arg)

    if proxy_url:
        _safe(co.set_proxy, proxy_url)

    info = {
        "system": system,
        "chrome": chrome_path,
        "headless": bool(headless),
        "port": real_port or "auto",
        "profile": profile_dir,
        "proxy": proxy_url or "无（直连）",
    }
    return co, info


def select_country(page, log=print) -> bool:
    """选择国家：美国（页面中英文都能匹配）"""
    country = page.ele("#sid-country")
    if not country:
        return False

    for token in ("United States", "美国"):
        try:
            country.click()
            country.input(token, clear=True)
        except Exception:
            continue
        time.sleep(1)

        items = page.eles("css:#sid-country-menu .sid-input-select-list__item") or \
                page.eles('xpath://div[@role="option"]')
        for item in items:
            txt = (item.text or "").strip()
            if txt in ("United States", "United States of America", "美国") or \
               "United States" in txt:
                item.click()
                log(f"   ✅ 已选中国家: {txt}")
                return True
    return False


def print_env(info: dict) -> None:
    print("🖥️  系统: {system}".format(**info))
    print("🌐 浏览器: {chrome}".format(**info))
    print("🪟 无头模式: {headless}   端口: {port}".format(**info))
    print("🕶️ 代理: {proxy}".format(**info))
