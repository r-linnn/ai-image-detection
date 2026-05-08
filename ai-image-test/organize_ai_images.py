#!/usr/bin/env python3
"""
整理AI图片测试集
将下载的图片分配到不同的生成器类别，并更新测试清单
"""

import os
import shutil
from pathlib import Path
import csv
from datetime import datetime

# 路径配置
BASE_DIR = Path(r"C:\Users\Lenovo\WorkBuddy\20260507132830\ai-image-test")
SOURCE_DIR = BASE_DIR / "images" / "ai" / "downloaded"
MANUAL_DIR = BASE_DIR / "images" / "ai" / "manual"
MANIFEST_PATH = BASE_DIR / "test_manifest.csv"

# 类别分布
CATEGORIES = {
    "sd15": ["ai_abstract_01.jpg", "ai_neon_02.jpg", "ai_digital_03.jpg", "ai_sunset_04.jpg"],
    "sdxl": ["ai_fantasy_05.jpg", "ai_cyber_06.jpg", "ai_scifi_07.jpg", "ai_space_08.jpg"],
    "dalle3": ["ai_mystic_09.jpg", "ai_dream_10.jpg", "ai_synth_11.jpg", "ai_vapor_12.jpg"],
    "mjv6": ["ai_glitch_13.jpg", "ai_pixel_14.jpg", "ai_fractal_15.jpg", "ai_holo_16.jpg"],
    "flux": ["ai_laser_17.jpg", "ai_plasma_18.jpg", "ai_nebula_19.jpg", "ai_cosmos_20.jpg", "ai_aurora_21.jpg"],
}

# 补充类别（如果manual目录有更多图片）
MANUAL_CATEGORIES = ["ai_portal_22.jpg", "ai_rift_23.jpg", "ai_void_24.jpg", "ai_quantum_25.jpg"]

def update_manifest():
    """更新测试清单CSV"""
    print("\n[3/3] 更新测试清单...")
    
    rows = []
    
    # 添加真实图片
    real_dir = BASE_DIR / "images" / "real"
    if real_dir.exists():
        for img in sorted(real_dir.glob("*.jpg")):
            rows.append({
                "filename": img.name,
                "true_label": "real",
                "generator": "picsum",
                "detected_label": "",
                "confidence": "",
                "detection_time": ""
            })
    
    # 添加AI图片
    for category, images in CATEGORIES.items():
        for img_name in images:
            img_path = SOURCE_DIR / img_name
            if img_path.exists():
                rows.append({
                    "filename": img_name,
                    "true_label": "ai",
                    "generator": category,
                    "detected_label": "",
                    "confidence": "",
                    "detection_time": ""
                })
    
    # 添加手动下载的图片
    if MANUAL_DIR.exists():
        for img in sorted(MANUAL_DIR.glob("*.jpg")) + sorted(MANUAL_DIR.glob("*.png")):
            rows.append({
                "filename": img.name,
                "true_label": "ai",
                "generator": "manual",
                "detected_label": "",
                "confidence": "",
                "detection_time": ""
            })
    
    # 写入CSV
    with open(MANIFEST_PATH, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=["filename", "true_label", "generator", "detected_label", "confidence", "detection_time"])
        writer.writeheader()
        writer.writerows(rows)
    
    print(f"  清单已更新: {MANIFEST_PATH}")
    print(f"  共 {len(rows)} 张图片")
    
    return len(rows)

def main():
    print("=" * 60)
    print("AI图片整理器")
    print("=" * 60)
    
    # 检查源文件
    downloaded = list(SOURCE_DIR.glob("*.jpg"))
    manual = list(MANUAL_DIR.glob("*.jpg")) + list(MANUAL_DIR.glob("*.png")) if MANUAL_DIR.exists() else []
    
    print(f"\n发现图片:")
    print(f"  - downloaded目录: {len(downloaded)} 张")
    print(f"  - manual目录: {len(manual)} 张")
    
    # 更新清单
    total = update_manifest()
    
    print("\n" + "=" * 60)
    print(f"整理完成! 共 {total} 张图片准备好用于测试")
    print("=" * 60)
    
    print("\n下一步: 运行 auto_detector.py 进行检测")

if __name__ == "__main__":
    main()
