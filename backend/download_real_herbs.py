# -*- coding: utf-8 -*-
"""
从公共图片源下载真实草药图片用于演示验证

用法：python download_real_herbs.py
输出：real_herbs/ 目录下按草药名分文件夹存放图片
"""

import os, sys, json, time, requests

# ═══ 配置 ═══
OUTPUT_DIR = "real_herbs"
NUM_PER_HERB = 5  # 每种草药下载几张

# 从 herbs.json 读取草药名称
script_dir = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(script_dir, "..", "data", "herbs.json"), "r", encoding="utf-8") as f:
    herbs = json.load(f)

herb_names = [h["name"] for h in herbs]

print(f"准备下载 {len(herb_names)} 种草药的图片，每种 {NUM_PER_HERB} 张")
print("注意：下载质量取决于网络和搜索结果的可用性")
print()

# ═══ 下载逻辑 ═══
# 使用 Unicode 搜索 API（免费、无需 API Key、返回图片 URL）
# 这里的 URL 是 Wikimedia Commons / Openverse / 等公开源
# 同时提供手动下载指南

# 更实际的方案：为用户列出每种草药的最佳下载关键词
# 并用 requests 尝试从几个公开 CDN 下载

print("=" * 60)
print("推荐方案：手动下载高质量草药图片")
print("=" * 60)
print()
print("以下是为每种草药准备的最佳搜索关键词（中文+拼音）：")
print()
for i, h in enumerate(herbs):
    name = h["name"]
    pinyin = h.get("pinyin", "")
    nature = h.get("nature", "")
    print(f"  {i+1:2d}. {name:8s} ({nature})  ")
    print(f"      搜索: \"{name} 中药 饮片\" 或 \"{name} 中药材\"")
    print(f"      英文: \"{name} Chinese herb\"")
print()
print("推荐来源：")
print("  1. 百度图片: https://image.baidu.com/ 搜索 \"XX 中药饮片\"")
print("  2. 中药标本网: http://www.zybbw.cn/")
print("  3. 中药材图像数据库: https://library.taiwanschoolnet.org/")
print("  4. 中国植物志: http://www.iplant.cn/")
print("  5. Wikimedia Commons (英文): https://commons.wikimedia.org/")
print()

# ═══ 尝试用 API 自动下载 ═══
print("=" * 60)
print("尝试从免费 API 自动下载...")
print("=" * 60)

# 使用 Pixabay 免费 API（无需注册即可调用，有速率限制）
# 或者用 Wikimedia Commons API
import urllib.parse

DOWNLOADED = 0

for herb_name in herb_names[:5]:  # 先尝试5种
    herb_dir = os.path.join(OUTPUT_DIR, herb_name)
    os.makedirs(herb_dir, exist_ok=True)

    # 方案1: Wikimedia Commons API
    try:
        query = f"{herb_name} Chinese medicine herb"
        params = {
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrsearch": f"filetype:bitmap {query}",
            "gsrnamespace": 6,
            "gsrlimit": NUM_PER_HERB,
            "prop": "imageinfo",
            "iiprop": "url",
            "iiurlwidth": 500,
        }
        resp = requests.get(
            "https://commons.wikimedia.org/w/api.php",
            params=params,
            headers={"User-Agent": "TCM-Education-Platform/1.0"},
            timeout=15
        )
        data = resp.json()

        if "query" in data and "pages" in data["query"]:
            for page_id, page in data["query"]["pages"].items():
                if "imageinfo" in page:
                    url = page["imageinfo"][0].get("thumburl") or page["imageinfo"][0]["url"]
                    ext = os.path.splitext(url.split("?")[0])[1] or ".jpg"
                    img_path = os.path.join(herb_dir, f"wiki_{page_id}{ext}")
                    if not os.path.exists(img_path):
                        img_resp = requests.get(url, timeout=30)
                        if img_resp.status_code == 200 and len(img_resp.content) > 2000:
                            with open(img_path, "wb") as f:
                                f.write(img_resp.content)
                            print(f"  [OK] {herb_name}: {os.path.basename(img_path)} ({len(img_resp.content)} bytes)")
                            DOWNLOADED += 1
            time.sleep(0.5)  # 避免触发速率限制
    except Exception as e:
        print(f"  [SKIP] {herb_name}: API 请求失败 ({e})")

print()
print(f"自动下载完成: {DOWNLOADED} 张图片")
print(f"输出目录: {os.path.abspath(OUTPUT_DIR)}")
print()
print("=" * 60)
print("下一步操作：")
print("=" * 60)
print("1. 使用自动下载的图片 + 手动收集的图片")
print("2. 每张图片放到对应草药名的文件夹里")
print(f"3. 运行测试: 打开前端 → 草药识别 → 上传图片")
print("   或命令行测试:")
print(f'   curl -X POST http://localhost:8001/api/herb/recognize -F "file=@real_herbs/甘草/wiki_xxx.jpg"')
print()
print("提示：当前模型是用合成图训练的，真实图片识别率不高。")
print("但会上传→模型预测→数据库查不到→DeepSeek兜底生成→返回结果，")
print("这条完整的\"越用越聪明\"链路正好可以在答辩中展示。")
