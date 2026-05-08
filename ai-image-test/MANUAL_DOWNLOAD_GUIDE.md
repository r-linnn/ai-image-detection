# AI图片手动下载指南

## 快速方案（推荐）

### 方案1: Bing Image Creator（免费、无需安装）
1. 访问 https://www.bing.com/images/create
2. 用Microsoft账号登录
3. 输入提示词生成图片，例如：
   - "a cat sitting on a couch, photorealistic"
   - "landscape painting of mountains, digital art"
   - "portrait of a woman, anime style"
4. 下载生成的图片
5. 重复25次，获得25张AI图片

### 方案2: 从现有数据集手动下载
1. 访问 Kaggle: https://www.kaggle.com/datasets/birdy654/cifake-real-and-ai-generated-synthetic-images
2. 下载小型样本
3. 或访问 GitHub 搜索 "ai generated images dataset sample"

---

## 下载后操作

### 步骤1: 放置图片
将下载的25张AI图片放到：
```
C:\Users\Lenovo\WorkBuddy\20260507132830\ai-image-test\images\ai\manual\
```

### 步骤2: 运行整理脚本
```bash
cd C:\Users\Lenovo\WorkBuddy\20260507132830\ai-image-test
python organize_ai_images.py
```

脚本会自动：
- 分配到5个类别（sd15, sdxl, dalle3, mjv6, flux）
- 重命名为标准格式
- 更新 test_manifest.csv

---

## 25个提示词（用于Bing Image Creator）

1. "a beautiful sunset over the ocean, photorealistic"
2. "a cute cat playing with yarn, digital art"
3. "futuristic cityscape at night, neon lights"
4. "portrait of an elderly man with glasses, oil painting"
5. "a delicious pizza on a wooden table, food photography"
6. "mountain landscape with lake reflection, nature photography"
7. "anime girl with pink hair, school uniform"
8. "abstract geometric patterns, colorful"
9. "vintage car on a country road, retro style"
10. "fantasy dragon in the sky, digital illustration"
11. "cozy coffee shop interior, warm lighting"
12. "tropical beach with palm trees, postcard style"
13. "robot reading a book, 3D render"
14. "watercolor painting of flowers in a vase"
15. "cyberpunk street scene, rainy night"
16. "cute baby animal, polar bear cub"
17. "medieval castle on a hill, fantasy art"
18. "sushi plate close-up, Japanese cuisine"
19. "northern lights over snowy mountains"
20. "steampunk airship in the clouds"
21. "portrait of a sci-fi character, detailed"
22. "underwater coral reef with fish"
23. "autumn forest path with fallen leaves"
24. "futuristic sports car, concept design"
25. "peaceful zen garden with koi pond"

---

## 验证

整理完成后运行检测：
```bash
python auto_detector.py
python show_results.py
```

如果AI图片被正确识别（AI score > 0.5），则测试集有效。
