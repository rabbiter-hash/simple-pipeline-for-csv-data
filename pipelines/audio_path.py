# -*- encoding: utf-8 -*- 
# @Time: 2026/1/28 15:45
# @Author: 、一叶孤城
# @Email: 28104511@qq.com
# @File: audio_path.py
# @IDE: PyCharm
# @Motto: ABC(Always Be Coding)

import csv
from datetime import datetime
from pathlib import Path
import os
from config import DATE_STR, AUDIO_ROOT, AUDIO_TEMPLATE, GRADE

def update_audio_path(input_csv: str, output_csv: str):
    """
    在 CSV 中新增 audio_path 列
    音频路径格式：
    static/audios/{YEARMONTH}/{GRADE}/{YYYYMMDD-bvid}.mp3
    """

    output_csv = Path(output_csv)
    output_csv.parent.mkdir(parents=True, exist_ok=True)

    tmp_csv = str(output_csv) + ".tmp"

    with open(input_csv, "r", encoding="utf-8-sig", newline="") as f_in, \
            open(tmp_csv, "w", encoding="utf-8-sig", newline="") as f_out:

        reader = csv.DictReader(f_in)
        if not reader.fieldnames:
            raise ValueError("CSV 没有字段头")

        # 构造新字段顺序：audio_path 紧跟 poster
        new_fields = []
        for field in reader.fieldnames:
            new_fields.append(field)
            if field == "poster":
                new_fields.append("audio_path")

        if "poster" not in reader.fieldnames:
            raise ValueError("CSV 中不存在 poster 列，add_audio 必须在 add_poster 之后运行")

        writer = csv.DictWriter(f_out, fieldnames=new_fields)
        writer.writeheader()

        for row in reader:
            bvid = (row.get("bvid") or "").strip()
            grade = (row.get("grade") or "default").strip()

            # row["audio_path"] = os.path.join(
            #     AUDIO_ROOT,
            #     DATE_STR[:6],  # YEARMONTH
            #     grade,
            #     f"{DATE_STR}-{bvid}.mp3"
            # ).replace("\\", "/")  # ⭐ 强制 URL 风格
            row['audio_path'] = AUDIO_TEMPLATE.format(bvid=bvid, grade=GRADE).replace("\\", "/")
            writer.writerow(row)

    os.replace(tmp_csv, output_csv)
    print(f"✅ [add_audio] audio_path 已生成，保存到 {output_csv}")
