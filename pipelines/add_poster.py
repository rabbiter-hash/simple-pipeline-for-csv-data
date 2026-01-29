# -*- encoding: utf-8 -*- 
# @Time: 2026/1/28 14:58
# @Author: 、一叶孤城
# @Email: 28104511@qq.com
# @File: add_poster.py
# @IDE: PyCharm
# @Motto: ABC(Always Be Coding)

# add_poster.py
import csv
import os
from pathlib import Path
from config import INPUT_CSV, OUTPUT_CSV, DATE_STR, POSTER_ROOT, POSTER_TEMPLATE

def add_poster(input_csv: str = INPUT_CSV, output_csv: str = OUTPUT_CSV):
    """
    为 CSV 文档在 bvid 后面增加 poster 列，并赋值封面路径
    :param csv_file_path: CSV 文件路径
    :param in_place: 是否原地更新 CSV
    """
    tmp_csv = output_csv + ".tmp"

    with open(input_csv, 'r', encoding='utf-8-sig', newline='') as f_in, \
            open(tmp_csv, 'w', encoding='utf-8-sig', newline='') as f_out:

        reader = csv.DictReader(f_in)
        # 新字段顺序，poster 紧跟 bvid 后
        new_fields = []
        for field in reader.fieldnames:
            new_fields.append(field)
            if field == "bvid":
                new_fields.append("poster")

        writer = csv.DictWriter(f_out, fieldnames=new_fields)
        writer.writeheader()

        for row in reader:
            # ⭐ poster 生成逻辑
            # 这个会生成\，我们要/，所以用下面代码：
            # row['poster'] = os.path.join(
            #     POSTER_ROOT,
            #     DATE_STR[:6],  # e.g., 202601
            #     f"{DATE_STR}-{row['bvid']}.webp"
            # ).replace('\\', '/')
            row['poster'] = POSTER_TEMPLATE.format(bvid=row['bvid']).replace("\\", "/")
            writer.writerow(row)

    # 安全覆盖输出
    os.replace(tmp_csv, output_csv)
    print(f"✅ [add_poster] poster 列已生成，保存到 {output_csv}")
