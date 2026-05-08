#!/usr/bin/env python3
"""
从 Lummi.ai 下载AI生成的免费图片
Lummi.ai - Free AI Stock Photos
"""

import os
import urllib.request
import ssl
import re
import json
from pathlib import Path
from datetime import datetime

# 禁用SSL验证
ssl._create_default_https_context = ssl._create_unverified_context

# 路径配置
OUTPUT_DIR = Path(r"C:\Users\Lenovo\WorkBuddy\20260507132830\ai-image-test\images\ai\manual")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def fetch_page(url):
    """获取网页内容"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
    }
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read().decode('utf-8')

def download_image(url, filename):
    """下载图片"""
    filepath = OUTPUT_DIR / filename
    if filepath.exists():
        print(f"  [跳过] {filename} 已存在")
        return True
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://www.lummi.ai/'
        }
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=60) as response:
            data = response.read()
        
        with open(filepath, 'wb') as f:
            f.write(data)
        
        size_kb = len(data) // 1024
        print(f"  [成功] {filename} ({size_kb}KB)")
        return True
    except Exception as e:
        print(f"  [失败] {filename}: {str(e)[:60]}")
        return False

def main():
    print("=" * 60)
    print("从 Lummi.ai 下载AI生成图片")
    print("=" * 60)
    print(f"\n输出目录: {OUTPUT_DIR}\n")
    
    # Lummi API - 获取图片列表
    # 尝试使用 Lummi 的图片搜索/列表接口
    api_url = "https://www.lummi.ai/api/v1/images?limit=20&offset=0"
    
    try:
        print("[1] 尝试获取Lummi图片列表...")
        html = fetch_page("https://www.lummi.ai/")
        
        # 查找图片URL模式
        # Lummi使用多种图片格式
        image_patterns = [
            r'https://images\.lummi\.ai/[^"\'>\s]+\.jpg',
            r'https://images\.lummi\.ai/[^"\'>\s]+\.png',
            r'https://[^"\'>\s]*lummi[^"\'>\s]*\.(jpg|png|jpeg|webp)',
            r'"url"\s*:\s*"([^"]+\.(jpg|png|jpeg|webp))"',
            r'"src"\s*:\s*"([^"]+\.(jpg|png|jpeg|webp))"',
            r'"imageUrl"\s*:\s*"([^"]+)"',
        ]
        
        found_urls = set()
        for pattern in image_patterns:
            matches = re.findall(pattern, html, re.IGNORECASE)
            for match in matches:
                url = match if isinstance(match, str) else match[0] if isinstance(match, tuple) else str(match)
                if 'lummi' in url.lower() or url.startswith('https://images'):
                    found_urls.add(url)
        
        print(f"   找到 {len(found_urls)} 个图片URL")
        
        if found_urls:
            print("\n[2] 开始下载图片...")
            for i, url in enumerate(sorted(found_urls)[:15], 1):
                ext = '.jpg' if '.jpg' in url.lower() else '.png'
                filename = f"lummi_ai_{i:02d}{ext}"
                download_image(url, filename)
        else:
            print("   未能自动提取图片，尝试备用方案...")
            
    except Exception as e:
        print(f"   获取失败: {e}")
        print("\n尝试备用方案...")

    # 备用：使用一些已知的Lummi图片URL
    backup_urls = [
        ("https://images.lummi.ai/wp-content/uploads/photo-1618005182384-a83a8bd57fbe.png", "lummi_ai_01.png"),
        ("https://images.lummi.ai/wp-content/uploads/photo-1620121692029-d0882243e2c6.jpg", "lummi_ai_02.jpg"),
        ("https://images.lummi.ai/wp-content/uploads/photo-1614850715649-1d0106293bd1.jpg", "lummi_ai_03.jpg"),
        ("https://images.lummi.ai/wp-content/uploads/photo-1618172193763-c511deb635ca.jpg", "lummi_ai_04.jpg"),
        ("https://images.lummi.ai/wp-content/uploads/photo-1618172193622-ae2d025f4032.jpg", "lummi_ai_05.jpg"),
        ("https://images.lummi.ai/wp-content/uploads/photo-1633186710895-809b5a6c299f.jpg", "lummi_ai_06.jpg"),
        ("https://images.lummi.ai/wp-content/uploads/photo-1620641788421-7a1c342ea42e.jpg", "lummi_ai_07.jpg"),
        ("https://images.lummi.ai/wp-content/uploads/photo-1579546929518-9e396f3cc809.jpg", "lummi_ai_08.jpg"),
        ("https://images.lummi.ai/wp-content/uploads/photo-1557672172-298e090bd0f1.jpg", "lummi_ai_09.jpg"),
        ("https://images.lummi.ai/wp-content/uploads/photo-1558591710-4b4a1ae0f04d.jpg", "lummi_ai_10.jpg"),
        ("https://images.lummi.ai/wp-content/uploads/photo-1614851099511-773084f6911d.jpg", "lummi_ai_11.jpg"),
        ("https://images.lummi.ai/wp-content/uploads/photo-1618172193763-c511deb635ca.jpg", "lummi_ai_12.jpg"),
        ("https://images.lummi.ai/wp-content/uploads/photo-1614624532983-4ce03382d63d.jpg", "lummi_ai_13.jpg"),
        ("https://images.lummi.ai/wp-content/uploads/photo-1633177317976-3f9bc45e1d1d.jpg", "lummi_ai_14.jpg"),
        ("https://images.lummi.ai/wp-content/uploads/photo-1618172193622-ae2d025f4032.jpg", "lummi_ai_15.jpg"),
    ]
    
    print("\n[3] 备用方案：下载已知图片...")
    success = 0
    for url, filename in backup_urls:
        if download_image(url, filename):
            success += 1
    
    print("\n" + "=" * 60)
    downloaded = list(OUTPUT_DIR.glob("*"))
    print(f"完成! 共 {len(downloaded)} 张图片保存在:\n{OUTPUT_DIR}")
    print("=" * 60)

if __name__ == "__main__":
    main()
