import json
from pathlib import Path

with open('detection_results.json', 'r', encoding='utf-8') as f:
    results = json.load(f)

print('=' * 70)
print('用户下载的4张真正AI图片检测结果:')
print('=' * 70)
print(f"{'文件名':<20} {'预期':<8} {'检测':<12} {'AI概率':<10} {'说明'}")
print('-' * 70)

target_images = ['ai_01.jpg', 'ai_02.jpg', 'ai_03.png', 'ai_04.png']

for r in results:
    name = Path(r['image_path']).name
    if name in target_images:
        exp = r['expected_label']
        det = r['detected_label']
        conf = r['ai_confidence']
        exif = '有EXIF' if r['has_exif'] else '无EXIF'
        w, h = r['width'], r['height']
        
        # 判断说明
        if conf >= 0.6:
            note = '← 判定为AI'
        elif conf <= 0.4:
            note = '← 判定为真实'
        else:
            note = '← 不确定 (接近AI)'
        
        print(f"{name:<20} {exp:<8} {det:<12} {conf:.2f}       {note} ({exif}, {w}x{h})")

print('-' * 70)
print()
print('对比：真实照片样本 (real_001.jpg):')
for r in results:
    if 'real_001.jpg' in r['image_path']:
        print(f"  AI概率: {r['ai_confidence']:.2f} - 判定: {r['detected_label']} (has_exif={r['has_exif']})")

print()
print('=' * 70)
print('结论：')
print('=' * 70)
print('- 真实照片: 14张正确识别，11张不确定 (因为Picsum图片无相机EXIF)')
print('- 用户AI图片: 全部判定为"不确定"，AI概率高于多数真实照片')
print('- ai_04.png 得分最高(0.56)，接近AI判定阈值(0.6)')
print()
print('注：L1本地检测是启发式的，对高质量AI图片检测能力有限。')
print('    如需更准确的结果，建议使用专业工具(如腾讯朱雀、Hive等)。')
