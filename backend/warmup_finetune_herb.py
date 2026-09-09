# -*- coding: utf-8 -*-
"""W2 热身微调：用 demo_images 的 4 张真实照片 + 增强，微调现有合成训练模型。

目的（架构先行）：
- 让本地模型对 demo 真图能给出「正确且高置信」的结果；
- 对其它真实新图保持低置信 → 落到 哈希缓存 / DeepSeek 视觉 兜底。
注意：真图仅 4 类各 1 张，属「示范热身」，非完整重训。

用法：python warmup_finetune_herb.py [epochs]
输出：覆盖 model_cache/herb_model.pth（原文件备份为 herb_model.pth.bak）
"""

import os, sys, random, glob, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import torch, torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from PIL import Image

import routers.herb as herb
from config import MODEL_CACHE_DIR

EPOCHS = int(sys.argv[1]) if len(sys.argv) > 1 else 4
BATCH_SIZE = 16
LR = 3e-5
IMG_SIZE = 224
REAL_AUG_N = 40          # 每张真图扩增张数
SYNTH_PER_CLASS = 8      # 每类取若干合成图做保留(防灾难性遗忘)

DEMO_DIR = os.path.join(os.path.dirname(__file__), "demo_images")
SYNTH_DIR = os.path.join(os.path.dirname(__file__), "herb_synthetic")

# 训练增强（与推理 transform 不同：随机裁剪/翻转/旋转/颜色抖动）
train_tf = transforms.Compose([
    transforms.RandomResizedCrop(IMG_SIZE, scale=(0.7, 1.0)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(20),
    transforms.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.25, hue=0.05),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

# 推理 transform（仅 resize）
infer_tf = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


class PairedDataset(Dataset):
    """(图像路径, 类索引) 列表；每次 getitem 实时增强。"""
    def __init__(self, items, transform):
        self.items = items
        self.transform = transform
    def __len__(self):
        return len(self.items)
    def __getitem__(self, i):
        path, label = self.items[i]
        img = Image.open(path).convert("RGB")
        return self.transform(img), label


def build_items(classes):
    items = []
    # 1) 真实照片：demo_images/<name>.jpg 每张扩 REAL_AUG_N 次
    real_files = sorted(glob.glob(os.path.join(DEMO_DIR, "*.jpg")))
    real_used = []
    for fp in real_files:
        name = os.path.splitext(os.path.basename(fp))[0]
        if name in classes:
            items += [(fp, classes.index(name))] * REAL_AUG_N
            real_used.append(name)
    print(f"真实照片: {real_used}  x {REAL_AUG_N} 增强")
    # 2) 合成图保留：每类随机 SYNTH_PER_CLASS 张
    for name in classes:
        files = glob.glob(os.path.join(SYNTH_DIR, name, "*.jpg"))
        random.seed(0)
        random.shuffle(files)
        for fp in files[:SYNTH_PER_CLASS]:
            items.append((fp, classes.index(name)))
    print(f"合成图保留: {len(classes)} 类 x {SYNTH_PER_CLASS} 张")
    return items


def evaluate(model, classes):
    """打印 demo 真图 + 各合成图代表的 top1 置信（用于定阈值）"""
    model.eval()
    print("\n=== 微调后置信度 === (threshold 当前 = %s)" % herb.HERB_LOCAL_CONF_THRESHOLD)
    probes = [(os.path.join(DEMO_DIR, f"{n}.jpg"), f"真图-{n}") for n in classes
              if os.path.exists(os.path.join(DEMO_DIR, f"{n}.jpg"))]
    probes += [(os.path.join(SYNTH_DIR, "甘草", "000.jpg"), "合成-甘草")]
    probes += [(os.path.join(SYNTH_DIR, "黄芪", "000.jpg"), "合成-黄芪")]
    with torch.no_grad():
        for path, tag in probes:
            img = Image.open(path).convert("RGB")
            t = infer_tf(img).unsqueeze(0)
            p = torch.softmax(model(t), dim=1)[0]
            conf, idx = p.max(0)
            print(f"{tag:8s} top={classes[int(idx)]:4s} conf={float(conf):.3f}")


def main():
    classes = herb._classes
    if herb._model is None:
        print("模型未加载，退出"); sys.exit(1)
    model = herb._model

    # 备份原模型
    model_path = os.path.join(MODEL_CACHE_DIR, "herb_model.pth")
    if os.path.exists(model_path):
        shutil.copyfile(model_path, model_path + ".bak")
        print(f"备份原模型 -> {model_path}.bak")

    items = build_items(classes)
    ds = PairedDataset(items, train_tf)
    ld = DataLoader(ds, batch_size=BATCH_SIZE, shuffle=True)

    print(f"训练样本: {len(ds)} (batch={BATCH_SIZE}, epochs={EPOCHS}, device=cpu)")
    model.train()
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=LR)

    for epoch in range(EPOCHS):
        total, correct, loss_sum = 0, 0, 0.0
        for imgs, labels in ld:
            optimizer.zero_grad()
            out = model(imgs)
            loss = criterion(out, labels)
            loss.backward()
            optimizer.step()
            loss_sum += loss.item() * imgs.size(0)
            correct += out.max(1).indices.eq(labels).sum().item()
            total += imgs.size(0)
        print(f"epoch {epoch+1}/{EPOCHS}: loss={loss_sum/total:.3f} acc={100*correct/total:.1f}%")

    # 保存并热重载到 herb 模块
    model.eval()
    torch.save(model.state_dict(), model_path)
    herb._model = None
    herb._classes = []
    herb._load_model()
    print(f"已保存并重载 -> {model_path}")
    evaluate(herb._model, herb._classes)


if __name__ == "__main__":
    main()
