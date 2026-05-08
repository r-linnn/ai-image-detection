import csv
from pathlib import Path

results = list(csv.DictReader(open(r'C:\Users\Lenovo\WorkBuddy\20260507132830\ai-image-test\detection_results.csv', encoding='utf-8-sig')))
print(f'Results: {len(results)} images')
print()
header = f'{"ID":<6} {"Exp":<5} {"Det":<10} {"Conf":<5} {"Band":<8} {"EXIF":<5} {"Meta":<5} {"Freq":<5} {"Pix":<5}'
print(header)
print('-' * 65)
for r in results:
    tid = Path(r['image_path']).name
    exp = r['expected_label']
    det = r['detected_label']
    conf = float(r['ai_confidence'])
    band = r['confidence_band']
    exif = r['has_exif']
    meta = float(r['metadata_score'])
    freq = float(r['frequency_score'])
    pix = float(r['pixel_score'])
    mark = ' ***' if exp != det else ''
    print(f'{tid[:20]:<20} {exp:<5} {det:<10} {conf:.2f}  {band:<8} {str(exif):<5} {meta:.2f}  {freq:.2f}  {pix:.2f}{mark}')

# Group by expected label
print()
print('=== By Generator ===')
generators = {}
for r in results:
    g = r['generator']
    if g not in generators:
        generators[g] = {'total': 0, 'correct': 0, 'uncertain': 0}
    generators[g]['total'] += 1
    if r['detected_label'] == 'Uncertain' or r['detected_label'] == 'Error':
        generators[g]['uncertain'] += 1
    elif r['detected_label'] == r['expected_label']:
        generators[g]['correct'] += 1

for g, s in generators.items():
    acc = s['correct'] / (s['total'] - s['uncertain']) if (s['total'] - s['uncertain']) > 0 else 0
    print(f'  {g:<25} {s["correct"]}/{s["total"]} correct, {s["uncertain"]} uncertain, acc={acc*100:.1f}%')
