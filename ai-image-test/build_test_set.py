#!/usr/bin/env python3
"""
AI Image Detection - Test Set Builder
Download real photos + generate test manifest (CSV/JSON/Excel)
Run: python build_test_set.py
"""

import os
import json
import csv
import requests
from pathlib import Path

BASE_DIR = Path(__file__).parent
REAL_DIR = BASE_DIR / "images" / "real"
AI_DIRS = {
    "sd15":  BASE_DIR / "images" / "ai" / "sd15",
    "sdxl":   BASE_DIR / "images" / "ai" / "sdxl",
    "dalle3": BASE_DIR / "images" / "ai" / "dalle3",
    "mjv6":  BASE_DIR / "images" / "ai" / "mjv6",
    "flux":   BASE_DIR / "images" / "ai" / "flux",
}

# Real photos: Lorem Picsum (free, no API key needed)
REAL_URL = "https://picsum.photos/seed/{seed}/800/600"

# Model display names
MODEL_NAMES = {
    "sd15":  "Stable Diffusion 1.5",
    "sdxl":  "Stable Diffusion XL",
    "dalle3": "DALL-E 3",
    "mjv6":  "Midjourney v6",
    "flux":   "Flux",
}

def ensure_dirs():
    REAL_DIR.mkdir(parents=True, exist_ok=True)
    for d in AI_DIRS.values():
        d.mkdir(parents=True, exist_ok=True)
    print("[OK] Directories ready")

def download_file(url, filepath):
    """Download url to filepath, return True on success."""
    try:
        r = requests.get(url, timeout=20, allow_redirects=True)
        r.raise_for_status()
        filepath.write_bytes(r.content)
        return True
    except Exception as e:
        print(f"      FAIL {filepath.name}: {e}")
        return False

def download_real_images(count=25):
    print(f"\n[Download] Real photos ({count} images)...")
    ok = 0
    for i in range(1, count + 1):
        f = REAL_DIR / f"real_{i:03d}.jpg"
        if f.exists():
            ok += 1
            continue
        url = REAL_URL.format(seed=f"real{i}")
        if download_file(url, f):
            print(f"      [{i}/{count}] OK {f.name} ({len(f.read_bytes())//1024}KB)")
            ok += 1
    print(f"[OK] Real photos: {ok}/{count}")
    return ok

def download_placeholder_ai(count_per_model=5):
    print(f"\n[Download] AI image placeholders ({count_per_model} per model)...")
    total = 0
    for prefix, d in AI_DIRS.items():
        for i in range(1, count_per_model + 1):
            f = d / f"{prefix}_{i:03d}.jpg"
            if f.exists():
                total += 1
                continue
            url = f"https://picsum.photos/seed/{prefix}{i}/800/600"
            if download_file(url, f):
                total += 1
    print(f"[OK] Placeholder images: {total}/{count_per_model * len(AI_DIRS)}")
    return total

def build_manifest():
    print("\n[Manifest] Building test manifest...")
    rows = []

    # Real images
    for f in sorted(REAL_DIR.glob("*.jpg")):
        rows.append({
            "test_id":        f"T{len(rows)+1:03d}",
            "image_path":     str(f.resolve()),
            "expected_label": "Real",
            "generator":      "Camera",
            "model_family":   "real",
            "need_replace":   False,
        })

    # AI placeholders
    for prefix, d in AI_DIRS.items():
        for f in sorted(d.glob("*.jpg")):
            rows.append({
                "test_id":        f"T{len(rows)+1:03d}",
                "image_path":     str(f.resolve()),
                "expected_label": "AI",
                "generator":      MODEL_NAMES[prefix],
                "model_family":   prefix,
                "need_replace":   True,
            })

    if not rows:
        print("  No images found, skipping manifest generation")
        return 0

    # JSON
    jpath = BASE_DIR / "test_manifest.json"
    with open(jpath, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    print(f"  [OK] JSON: {jpath} ({len(rows)} records)")

    # CSV (Excel opens this natively)
    cpath = BASE_DIR / "test_manifest.csv"
    with open(cpath, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"  [OK] CSV:  {cpath}")

    # Excel (requires openpyxl)
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
        xpath = BASE_DIR / "test_manifest.xlsx"
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "TestManifest"
        headers = list(rows[0].keys())
        # Header style
        hdr_fill = PatternFill("solid", fgColor="366092")
        hdr_font = Font(bold=True, color="FFFFFF")
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.font = hdr_font
            cell.fill = hdr_fill
            cell.alignment = Alignment(horizontal="center")
        # Data rows
        for r_idx, row in enumerate(rows, 2):
            for c_idx, key in enumerate(headers, 1):
                ws.cell(row=r_idx, column=c_idx, value=row[key])
        # Auto column width
        for col in ws.columns:
            max_len = max(len(str(c.value or "")) for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(max_len + 2, 60)
        wb.save(xpath)
        print(f"  [OK] Excel: {xpath}")
    except ImportError:
        print("  [SKIP] openpyxl not installed, Excel skipped (CSV works in Excel)")

    return len(rows)

def print_next_steps():
    print("\n" + "=" * 62)
    print("  NEXT STEPS")
    print("=" * 62)
    print("""
Option A: Quick test with placeholder images (already downloaded)
  -> Use images in ./images/ to test the AI Image Detection skill flow

Option B: Replace placeholders with real AI-generated images (recommended)
  1. Download from Kaggle (free, register required):
     https://www.kaggle.com/datasets/rhythmghai/ai-vs-real-images-dataset
  2. Or from HuggingFace:
     https://huggingface.co/datasets/Hemg/AI-Generated-vs-Real-Images-Datasets
  3. Copy AI images into the matching folders:
     images/ai/sd15/  <- SD 1.5 images
     images/ai/sdxl/   <- SD XL images
     ...
  4. Re-run this script to update the manifest

Option C: Use MNW Benchmark (academic standard, 50000+ samples)
  -> GitHub: https://github.com/microsoft/MNW
  -> Best for per-model accuracy testing

How to run AI Image Detection skill:
  1. Open WorkBuddy, type: @skill://AI Image Detection
  2. Upload or point to an image in ./images/
  3. The skill will guide you through multi-tool verification
  4. Record results and compare with test_manifest.csv
""")

if __name__ == "__main__":
    print("=" * 62)
    print("  AI Image Detection - Test Set Builder")
    print("=" * 62)
    ensure_dirs()
    n_real = download_real_images(count=25)
    n_ai   = download_placeholder_ai(count_per_model=5)
    n_total = build_manifest()
    print(f"\n[OK] Done! {n_total} test records ({n_real} real + {n_ai} placeholders)")
    print_next_steps()
