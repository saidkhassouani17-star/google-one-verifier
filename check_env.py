"""环境自检：Python / 依赖 / Chrome / Playwright / 代理"""
import os
import platform
import sys

OK = "✅"
NO = "❌"
WARN = "⚠️"


def line(name, ok, detail=""):
    print(f"{OK if ok else NO} {name}" + (f"  →  {detail}" if detail else ""))
    return ok


def main():
    print("=" * 64)
    print("  环境自检")
    print("=" * 64)
    print(f"系统: {platform.system()} {platform.release()}   架构: {platform.machine()}")
    print(f"Python: {sys.version.split()[0]}   路径: {sys.executable}")
    print(f"DISPLAY: {os.getenv('DISPLAY') or '无（服务器/无桌面）'}")
    print("-" * 64)

    ok = True

    for mod in ("httpx", "PIL", "DrissionPage", "dotenv"):
        try:
            __import__(mod)
            ok &= line(f"依赖 {mod}", True)
        except Exception as e:
            ok &= line(f"依赖 {mod}", False, str(e))

    try:
        import playwright  # noqa: F401
        line("依赖 playwright", True)
    except Exception as e:
        line("依赖 playwright", False, f"{e}（可选，会自动用系统 Chrome 截图）")

    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from one.chrome_path import find_chrome, chrome_hint

        chrome = find_chrome()
        ok &= line("Chrome/Chromium", bool(chrome), chrome or chrome_hint())
    except Exception as e:
        ok &= line("Chrome/Chromium", False, str(e))

    try:
        from utils.proxy import get_system_proxy

        proxy = get_system_proxy()
        line("系统代理", True, proxy or "未检测到，将直连")
    except Exception as e:
        line("系统代理", False, str(e))

    print("-" * 64)
    if ok:
        print(f"{OK} 环境就绪，可以运行：python3 verify_one.py \"<رابط التحقق>\"")
    else:
        print(f"{NO} 有缺项，请先执行：bash install.sh")
    print("=" * 64)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
