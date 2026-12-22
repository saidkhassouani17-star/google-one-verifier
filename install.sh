#!/usr/bin/env bash
# 一键安装依赖（Debian / Ubuntu 服务器）
set -e
cd "$(dirname "$0")"

PY="${PYTHON:-python3}"
echo "==> Python: $($PY -V)"

echo "==> 安装 Python 依赖"
$PY -m pip install --upgrade pip
$PY -m pip install -r requirements.txt

echo "==> 检查 Chrome / Chromium"
if command -v google-chrome >/dev/null 2>&1 || command -v chromium >/dev/null 2>&1 || command -v chromium-browser >/dev/null 2>&1; then
  echo "    已安装，跳过"
else
  echo "    未安装，开始安装 Google Chrome"
  if command -v apt-get >/dev/null 2>&1; then
    sudo apt-get update
    sudo apt-get install -y wget ca-certificates fonts-liberation libnss3 libatk1.0-0 libatk-bridge2.0-0 \
      libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2
    wget -q -O /tmp/google-chrome.deb https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
    sudo apt-get install -y /tmp/google-chrome.deb
  else
    echo "    请手动安装 Chrome 后重试"
  fi
fi

echo "==> 安装 Playwright 浏览器（失败不影响主流程，会自动用系统 Chrome）"
$PY -m playwright install chromium || echo "    [跳过] playwright chromium 下载失败"
sudo $PY -m playwright install-deps chromium || true

echo "==> 环境自检"
$PY check_env.py

echo ""
echo "安装完成。运行："
echo "  $PY verify_one.py \"<الرابط>\""
