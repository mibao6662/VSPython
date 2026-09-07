# -*- coding: utf-8 -*-
"""
一键合成训练数据 + 训练 MobileNetV3 草药分类模型

用法：python train_herb_model.py
输出：model_cache/herb_model.pth + model_cache/herb_classes.json
"""

import os, sys, json, random, math
import torch, torch.nn as nn, torch.optim as optim
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms, models
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
log = logging.getLogger(__name__)

# ═══ 配置 ═══
DATA_DIR   = "herb_synthetic"       # 合成图片输出目录
OUT_DIR    = "model_cache"          # 模型输出目录
MODEL_PATH = os.path.join(OUT_DIR, "herb_model.pth")
CLASS_PATH = os.path.join(OUT_DIR, "herb_classes.json")
IMG_SIZE   = 224
EPOCHS     = 25
BATCH_SIZE = 16
LR         = 0.001
DEVICE     = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# 草药属性 → 颜色映射
NATURE_COLORS = {
    "温":   (220, 140, 80),
    "热":   (200, 60, 40),
    "寒":   (80, 140, 210),
    "凉":   (100, 180, 200),
    "平":   (130, 160, 100),
    "微温": (200, 160, 100),
    "微寒": (100, 150, 190),
}

TASTE_PATTERNS = {
    "甘": "dots", "苦": "stripes", "辛": "crosshatch",
    "酸": "grid", "咸": "waves", "淡": "plain",
}


def load_herbs():
    """加载 herbs.json"""
    path = os.path.join(os.path.dirname(__file__), "..", "data", "herbs.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_herb_colors(herb):
    """根据草药属性生成主色和辅色"""
    nature = herb.get("nature", "平")
    tastes = herb.get("taste", ["甘"])
    main = NATURE_COLORS.get(nature, (130, 160, 100))
    secondary = tuple(min(c + 60, 255) for c in main)
    return main, secondary, tastes


def draw_texture(draw, size, pattern, color):
    """在图片上绘制纹理"""
    w, h = size, size
    alpha_color = (*color, 40)
    if pattern == "dots":
        for _ in range(80):
            x, y, r = random.randint(0, w), random.randint(0, h), random.randint(8, 25)
            draw.ellipse([x-r, y-r, x+r, y+r], fill=alpha_color)
    elif pattern == "stripes":
        for i in range(0, w, random.randint(12, 24)):
            draw.rectangle([i, 0, i + random.randint(4, 10), h], fill=alpha_color)
    elif pattern == "crosshatch":
        for i in range(0, w, random.randint(15, 30)):
            draw.line([(i, 0), (i, h)], fill=alpha_color, width=2)
            draw.line([(0, i), (w, i)], fill=alpha_color, width=2)
    elif pattern == "grid":
        for i in range(0, w, 25):
            draw.line([(i, 0), (i, h)], fill=alpha_color, width=1)
            draw.line([(0, i), (w, i)], fill=alpha_color, width=1)
    elif pattern == "waves":
        for i in range(0, h, 8):
            points = [(x, i + int(6 * math.sin(x / 20.0))) for x in range(0, w, 4)]
            draw.line(points, fill=alpha_color, width=2)


def generate_synthetic_images(herbs):
    """为每种草药生成合成训练图片"""
    os.makedirs(DATA_DIR, exist_ok=True)

    for herb in herbs:
        name = herb["name"]
        herb_dir = os.path.join(DATA_DIR, name)
        os.makedirs(herb_dir, exist_ok=True)

        main_color, sec_color, tastes = get_herb_colors(herb)
        pattern = TASTE_PATTERNS.get(tastes[0], "plain") if tastes else "plain"

        for i in range(60):  # 每种60张
            img = Image.new("RGB", (IMG_SIZE, IMG_SIZE), main_color)
            overlay = Image.new("RGBA", (IMG_SIZE, IMG_SIZE), (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay, "RGBA")

            # 随机纹理
            draw_texture(draw, IMG_SIZE, pattern, sec_color)
            if len(tastes) > 1:
                pattern2 = TASTE_PATTERNS.get(tastes[1], "plain")
                draw_texture(draw, IMG_SIZE, pattern2,
                             tuple(min(c + 100, 255) for c in main_color))

            # 随机噪点
            for _ in range(random.randint(30, 80)):
                x, y = random.randint(0, IMG_SIZE-1), random.randint(0, IMG_SIZE-1)
                c = random.randint(0, 40)
                draw.point((x, y), fill=(c, c, c, random.randint(20, 60)))

            img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

            # 轻微模糊 / 旋转
            if random.random() > 0.5:
                img = img.filter(ImageFilter.GaussianBlur(radius=random.uniform(0.2, 1.2)))
            if random.random() > 0.3:
                img = img.rotate(random.uniform(-15, 15), fillcolor=main_color)

            img.save(os.path.join(herb_dir, f"{i:03d}.jpg"), quality=85)

        log.info(f"  {name}: 60 张 ({herb['nature']}, {','.join(tastes)}) → RGB{main_color}")

    log.info(f"共 {len(herbs)} 种草药，{len(herbs)*60} 张合成图片")


# ═══ 训练 ═══
def train():
    herbs = load_herbs()

    # 1. 生成数据
    log.info("=== 步骤 1: 生成合成训练数据 ===")
    generate_synthetic_images(herbs)

    # 2. 数据增强
    train_tf = transforms.Compose([
        transforms.RandomResizedCrop(IMG_SIZE, scale=(0.7, 1.0)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(20),
        transforms.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.2),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ])

    # 3. 加载
    log.info("=== 步骤 2: 加载数据集 ===")
    from torchvision.datasets import ImageFolder
    dataset = ImageFolder(DATA_DIR, transform=train_tf)
    classes = dataset.classes

    n = len(dataset)
    n_train = int(n * 0.8)
    n_val = n - n_train
    train_ds, val_ds = torch.utils.data.random_split(dataset, [n_train, n_val])

    train_ld = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True)
    val_ld = DataLoader(val_ds, batch_size=BATCH_SIZE)

    log.info(f"类别: {len(classes)}, 训练: {n_train}, 验证: {n_val}")

    # 4. 构建模型
    log.info("=== 步骤 3: 构建 MobileNetV3-Small ===")
    model = models.mobilenet_v3_small(weights="DEFAULT")
    in_feat = model.classifier[3].in_features
    model.classifier[3] = nn.Linear(in_feat, len(classes))
    model = model.to(DEVICE)

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=LR)
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=8, gamma=0.5)

    # 5. 训练循环
    log.info("=== 步骤 4: 训练 ===")
    best_acc = 0.0
    for epoch in range(EPOCHS):
        model.train()
        total_loss, correct, total = 0.0, 0, 0
        for imgs, labels in train_ld:
            imgs, labels = imgs.to(DEVICE), labels.to(DEVICE)
            optimizer.zero_grad()
            loss = criterion(model(imgs), labels)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
            _, pred = model(imgs).max(1)
            correct += pred.eq(labels).sum().item()
            total += labels.size(0)
        scheduler.step()

        # 验证
        model.eval()
        v_correct, v_total = 0, 0
        with torch.no_grad():
            for imgs, labels in val_ld:
                imgs, labels = imgs.to(DEVICE), labels.to(DEVICE)
                _, pred = model(imgs).max(1)
                v_correct += pred.eq(labels).sum().item()
                v_total += labels.size(0)

        train_acc = 100.0 * correct / total
        val_acc = 100.0 * v_correct / v_total

        log.info(f"Epoch {epoch+1:2d}/{EPOCHS} | Train: {train_acc:.1f}% | Val: {val_acc:.1f}%")

        if val_acc > best_acc:
            best_acc = val_acc
            os.makedirs(OUT_DIR, exist_ok=True)
            torch.save(model.state_dict(), MODEL_PATH)
            with open(CLASS_PATH, "w", encoding="utf-8") as f:
                json.dump(classes, f, ensure_ascii=False, indent=2)
            log.info(f"  >>> 保存最佳模型 ({val_acc:.1f}%)")

    log.info(f"=== 训练完成! 最佳准确率: {best_acc:.1f}% ===")
    log.info(f"模型: {MODEL_PATH}")
    log.info(f"类别: {CLASS_PATH}")

    # 6. 重置分类器缓存（下次请求自动加载新模型）
    import routers.herb as herb_module
    herb_module._model = None
    herb_module._classes = []
    herb_module._load_model()
    log.info("模型已加载到分类器")


if __name__ == "__main__":
    train()
