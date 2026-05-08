import json
from pathlib import Path

manifest = []
base = Path('images')

# 真实照片
for img in sorted((base / 'real').glob('*')):
    manifest.append({
        'image_path': str(img.absolute()),
        'expected_label': 'Real',
        'generator': 'Camera'
    })

# 用户下载的AI图片
for img in sorted((base / 'ai' / 'manual').glob('ai_0*.jpg')):
    manifest.append({
        'image_path': str(img.absolute()),
        'expected_label': 'AI',
        'generator': 'RealAI'
    })
for img in sorted((base / 'ai' / 'manual').glob('ai_0*.png')):
    manifest.append({
        'image_path': str(img.absolute()),
        'expected_label': 'AI',
        'generator': 'RealAI'
    })

with open('test_manifest_full.json', 'w', encoding='utf-8') as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)

real_count = sum(1 for m in manifest if m['expected_label'] == 'Real')
ai_count = sum(1 for m in manifest if m['expected_label'] == 'AI')
print(f'清单已创建: {len(manifest)}张 (Real={real_count}, AI={ai_count})')
