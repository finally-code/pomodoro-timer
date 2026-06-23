"""从 npmmirror 下载 Electron 二进制并解压"""
import urllib.request
import zipfile
import os
import sys

ELECTRON_VERSION = "35.7.5"
MIRROR = "https://registry.npmmirror.com/-/binary/electron/"
DIST_DIR = os.path.join("node_modules", "electron", "dist")

# 检测系统架构
arch = "x64"  # Windows x64
filename = f"electron-v{ELECTRON_VERSION}-win32-{arch}.zip"
url = f"{MIRROR}v{ELECTRON_VERSION}/{filename}"

print(f"下载: {url}")
print(f"目标: {DIST_DIR}")

os.makedirs(DIST_DIR, exist_ok=True)

try:
    zip_path = os.path.join(DIST_DIR, filename)
    urllib.request.urlretrieve(url, zip_path)
    print(f"下载完成: {zip_path}")

    with zipfile.ZipFile(zip_path, 'r') as zf:
        zf.extractall(DIST_DIR)
    print("解压完成!")

    os.remove(zip_path)
    print(f"清理临时文件: {zip_path}")

    # 列出 dist 目录
    print("\nDist 目录内容:")
    for item in os.listdir(DIST_DIR):
        print(f"  {item}")

    print("\n✅ Electron 安装成功! 运行: npx electron .")
except Exception as e:
    print(f"❌ 错误: {e}", file=sys.stderr)
    sys.exit(1)