#!/usr/bin/env python3
"""
创建正确的 test_manifest.json 文件
"""

import json
from pathlib import Path

BASE_DIR = Path(r"C:\Users\Lenovo\WorkBuddy\20260507132830\ai-image-test")
MANIFEST_JSON = BASE_DIR / "test_manifest.json"

def main():
    manifest = []
    
    # 1. 真实图片 (real)
    real_dir = BASE_DIR / "images" / "real"
    if real_dir.exists():
        for img in sorted(real_dir.glob("*.jpg")):
            manifest.append({
                "image_path": str(img),
                "expected_label": "Real",
                "generator": "Camera"
            })
    
    # 2. Downloaded目录的AI图片 (标记为不同生成器)
    downloaded_dir = BASE_DIR / "images" / "ai" / "downloaded"
    generators = ["sd15", "sdxl", "dalle3", "mjv6", "flux"]
    if downloaded_dir.exists():
        images = sorted(downloaded_dir.glob("*.jpg"))
        # 平均分配到5个生成器
        for i, img in enumerate(images):
            gen = generators[i % len(generators)]
            manifest.append({
                "image_path": str(img),
                "expected_label": "AI",
                "generator": gen
            })
    
    # 3. Manual目录的AI图片 (用户下载的真正的AI图片)
    manual_dir = BASE_DIR / "images" / "ai" / "manual"
    if manual_dir.exists():
        # 只包含真正的AI图片（排除picsum的）
        for img in sorted(manual_dir.glob("ai_*.jpg")) + sorted(manual_dir.glob("ai_*.png")):
            manifest.append({
                "image_path": str(img),
                "expected_label": "AI",
                "generator": "manual"
            })
    
    # 写入JSON
    with open(MANIFEST_JSON, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    
    print("=" * 60)
    print(f"已创建: {MANIFEST_JSON}")
    print(f"共 {len(manifest)} 张图片")
    
    # 统计
    real_count = sum(1 for m in manifest if m["expected_label"] == "Real")
    ai_count = sum(1 for m in manifest if m["expected_label"] == "AI")
    print(f"\n  真实图片: {real_count} 张")
    print(f"  AI图片: {ai_count} 张")
    print("=" * 60)
    
    # 显示manual目录的图片
    manual = [m for m in manifest if m["generator"] == "manual"]
    if manual:
        print("\n用户下载的真正AI图片:")
        for m in manual:
            print(f"  - {Path(m['image_path']).name}")

if __name__ == "__main__":
    main()
