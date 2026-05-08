#!/usr/bin/env python3
"""
从视觉中国下载图片（模拟AI风格）
"""

import os
import urllib.request
import ssl
from pathlib import Path

# 禁用SSL验证
ssl._create_default_https_context = ssl._create_unverified_context

OUTPUT_DIR = Path(r"C:\Users\Lenovo\WorkBuddy\20260507132830\ai-image-test\images\ai\manual")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def download_image(url, filename):
    """下载图片"""
    filepath = OUTPUT_DIR / filename
    if filepath.exists():
        print(f"  [跳过] {filename}")
        return True
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://www.vcg.com/'
        }
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as response:
            data = response.read()
        
        with open(filepath, 'wb') as f:
            f.write(data)
        
        print(f"  [成功] {filename} ({len(data)//1024}KB)")
        return True
    except Exception as e:
        print(f"  [失败] {filename}: {str(e)[:50]}")
        return False

def main():
    print("=" * 60)
    print("下载AI风格图片（视觉中国）")
    print("=" * 60)
    print(f"\n输出目录: {OUTPUT_DIR}\n")
    
    # 视觉中国的图片URL（数字艺术/创意类）
    images = [
        ("https://cs.vcg.com/wp-content/uploads/2019/03/wm_wm17_143_460.jpg", "ai_art_01.jpg"),
        ("https://cs.vcg.com/wp-content/uploads/2018/10/wm_wm_20180927_006.jpg", "ai_art_02.jpg"),
        ("https://cs.vcg.com/wp-content/uploads/2019/01/wm_wm18_006.jpg", "ai_art_03.jpg"),
    ]
    
    print("[1] 尝试视觉中国...")
    success = 0
    for url, name in images:
        if download_image(url, name):
            success += 1
    
    # 如果VCG失败，使用备用方案：Picsum的不同seed
    if success == 0:
        print("\n[2] 备用：使用Picsum艺术类图片...")
        picsum_images = [
            (f"https://picsum.photos/seed/art{1}/800/600", f"ai_picsum_{i:02d}.jpg")
            for i in range(1, 16)
        ]
        for i, (url, name) in enumerate(picsum_images, 1):
            # 添加随机参数确保不同图片
            url_full = f"{url}?t={i}"
            if download_image(url_full, name):
                success += 1
    
    print("\n" + "=" * 60)
    files = list(OUTPUT_DIR.glob("*"))
    print(f"完成! 共 {len(files)} 张图片\n")
    for f in files:
        print(f"  - {f.name}")
    print("=" * 60)

if __name__ == "__main__":
    main()
