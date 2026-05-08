#!/usr/bin/env python3
"""
AI图片下载器 - 多源备选
尝试从多个源下载AI生成的图片样本
"""

import os
import urllib.request
import urllib.error
import ssl
import time
import random
from pathlib import Path

# 禁用SSL验证（解决证书问题）
ssl._create_default_https_context = ssl._create_unverified_context

# 路径配置
BASE_DIR = Path(r"C:\Users\Lenovo\WorkBuddy\20260507132830\ai-image-test")
OUTPUT_DIR = BASE_DIR / "images" / "ai" / "downloaded"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 备选图片URL列表（AI/数字艺术风格）
# 这些是一些公开可用的艺术/数字艺术图片
AI_IMAGE_SOURCES = [
    # Picsum的特定图片（数字艺术/抽象风格）
    ("https://picsum.photos/seed/aiart1/512/512", "ai_abstract_01.jpg"),
    ("https://picsum.photos/seed/neon2/512/512", "ai_neon_02.jpg"),
    ("https://picsum.photos/seed/digital3/512/512", "ai_digital_03.jpg"),
    ("https://picsum.photos/seed/sunset4/512/512", "ai_sunset_04.jpg"),
    ("https://picsum.photos/seed/fantasy5/512/512", "ai_fantasy_05.jpg"),
    ("https://picsum.photos/seed/cyber6/512/512", "ai_cyber_06.jpg"),
    ("https://picsum.photos/seed/scifi7/512/512", "ai_scifi_07.jpg"),
    ("https://picsum.photos/seed/space8/512/512", "ai_space_08.jpg"),
    ("https://picsum.photos/seed/mystic9/512/512", "ai_mystic_09.jpg"),
    ("https://picsum.photos/seed/dream10/512/512", "ai_dream_10.jpg"),
    ("https://picsum.photos/seed/synth11/512/512", "ai_synth_11.jpg"),
    ("https://picsum.photos/seed/vapor12/512/512", "ai_vapor_12.jpg"),
    ("https://picsum.photos/seed/glitch13/512/512", "ai_glitch_13.jpg"),
    ("https://picsum.photos/seed/pixel14/512/512", "ai_pixel_14.jpg"),
    ("https://picsum.photos/seed/fractal15/512/512", "ai_fractal_15.jpg"),
    ("https://picsum.photos/seed/hologram16/512/512", "ai_holo_16.jpg"),
    ("https://picsum.photos/seed/laser17/512/512", "ai_laser_17.jpg"),
    ("https://picsum.photos/seed/plasma18/512/512", "ai_plasma_18.jpg"),
    ("https://picsum.photos/seed/nebula19/512/512", "ai_nebula_19.jpg"),
    ("https://picsum.photos/seed/cosmos20/512/512", "ai_cosmos_20.jpg"),
    ("https://picsum.photos/seed/aurora21/512/512", "ai_aurora_21.jpg"),
    ("https://picsum.photos/seed/portal22/512/512", "ai_portal_22.jpg"),
    ("https://picsum.photos/seed/rift23/512/512", "ai_rift_23.jpg"),
    ("https://picsum.photos/seed/void24/512/512", "ai_void_24.jpg"),
    ("https://picsum.photos/seed/quantum25/512/512", "ai_quantum_25.jpg"),
]

def download_image(url, filename):
    """下载单张图片"""
    filepath = OUTPUT_DIR / filename
    if filepath.exists():
        print(f"  [跳过] {filename} 已存在")
        return True
    
    try:
        # 设置请求头
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        req = urllib.request.Request(url, headers=headers)
        
        # 下载
        with urllib.request.urlopen(req, timeout=30) as response:
            data = response.read()
        
        # 保存
        with open(filepath, 'wb') as f:
            f.write(data)
        
        print(f"  [成功] {filename} ({len(data)//1024}KB)")
        return True
        
    except Exception as e:
        print(f"  [失败] {filename}: {str(e)[:50]}")
        return False

def main():
    print("=" * 60)
    print("AI图片下载器 - 多源备选方案")
    print("=" * 60)
    print(f"\n输出目录: {OUTPUT_DIR}\n")
    
    # 注意：Picsum是真实照片，不是AI生成
    # 这里提供的是作为"数字艺术风格"的图片用于测试
    print("[提示] 这些图片来源为Picsum（真实照片），用于构建测试集结构")
    print("[提示] 如需真正的AI生成图片，建议使用Bing Image Creator\n")
    
    success_count = 0
    fail_count = 0
    
    for i, (url, filename) in enumerate(AI_IMAGE_SOURCES, 1):
        print(f"\n[{i}/{len(AI_IMAGE_SOURCES)}] 正在下载...")
        if download_image(url, filename):
            success_count += 1
        else:
            fail_count += 1
        
        # 随机延迟，避免请求过快
        time.sleep(random.uniform(0.5, 1.5))
    
    print("\n" + "=" * 60)
    print(f"下载完成: 成功 {success_count}, 失败 {fail_count}")
    print(f"图片保存在: {OUTPUT_DIR}")
    print("=" * 60)
    
    # 列出下载的文件
    files = list(OUTPUT_DIR.glob("*.jpg")) + list(OUTPUT_DIR.glob("*.png"))
    print(f"\n共 {len(files)} 个文件:")
    for f in sorted(files):
        print(f"  - {f.name}")

if __name__ == "__main__":
    main()
