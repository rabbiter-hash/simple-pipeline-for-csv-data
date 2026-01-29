# -*- encoding: utf-8 -*- 
# @Time: 2026/1/28 14:58
# @Author: 、一叶孤城
# @Email: 28104511@qq.com
# @File: add_slug.py
# @IDE: PyCharm
# @Motto: ABC(Always Be Coding)

# -*- encoding: utf-8 -*-
# add_slug.py

# -*- encoding: utf-8 -*-
# add_slug.py

import csv
import re
from pathlib import Path

try:
    from pypinyin import lazy_pinyin
except Exception:
    lazy_pinyin = None

from config import INPUT_CSV, OUTPUT_CSV


def to_slug(title: str, fallback: str = "") -> str:
    """
    将标题转换为 URL-friendly slug：
    - 清洗中英文标点、逗号、特殊字符
    - 优先使用 pypinyin
    - 小写 + 连字符
    """
    t = (title or "").strip()
    if not t:
        return fallback.lower() if fallback else ""

    # 1️⃣ 预清洗：统一常见中英文标点为空格
    t = re.sub(
        r"[，。,！!？?\(\)（）【】\[\]{}<>《》“”\"'、/\\|+*=&^%$#@~`]",
        " ",
        t
    )

    # 2️⃣ 转拼音（如果可用）
    if lazy_pinyin is not None:
        try:
            t = " ".join(lazy_pinyin(t))
        except Exception:
            pass

    # 3️⃣ slug 规范化
    t = t.lower()
    t = re.sub(r"[^a-z0-9]+", "-", t)
    t = re.sub(r"-{2,}", "-", t).strip("-")

    return t or (fallback.lower() if fallback else "")


def add_slug(input_csv: str = INPUT_CSV, output_csv: str = OUTPUT_CSV):
    """
    在 title 后增加 slug 列（pipeline step）
    """
    # ✅ 确保输出目录存在
    Path(output_csv).parent.mkdir(parents=True, exist_ok=True)

    tmp_csv = output_csv + ".tmp"

    with open(input_csv, "r", encoding="utf-8-sig", newline="") as f_in, \
         open(tmp_csv, "w", encoding="utf-8-sig", newline="") as f_out:

        reader = csv.DictReader(f_in)
        fieldnames = reader.fieldnames or []

        if "title" not in fieldnames:
            raise ValueError("CSV 缺少 title 列，无法生成 slug")

        # 构造新字段顺序：slug 紧跟 title
        new_fields = []
        for f in fieldnames:
            new_fields.append(f)
            if f == "title":
                new_fields.append("slug")

        writer = csv.DictWriter(f_out, fieldnames=new_fields)
        writer.writeheader()

        for row in reader:
            title = row.get("title", "")
            bvid = row.get("bvid", "")
            row["slug"] = to_slug(title, fallback=bvid)
            writer.writerow(row)

    # 原子替换
    Path(tmp_csv).replace(output_csv)

    print(f"✅ [add_slug] slug 列已生成 → {output_csv}")
