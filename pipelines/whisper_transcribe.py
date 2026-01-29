# -*- encoding: utf-8 -*- 
# @Time: 2026/1/28 15:54
# @Author: 、一叶孤城
# @Email: 28104511@qq.com
# @File: whisper_transcribe.py
# @IDE: PyCharm
# @Motto: ABC(Always Be Coding)

import csv
import os
import time
from pathlib import Path
from opencc import OpenCC
import torch
import whisper
from tqdm import tqdm
from config import DATE_STR, AUDIO_ROOT, OUTPUT_CSV, WHISPER_MODEL_DIR, WHISPER_MODEL

# Whisper 模型缓存目录
os.environ['XDG_CACHE_HOME'] = WHISPER_MODEL_DIR
# os.environ["IMAGEIO_FFMPEG_EXE"] = r"E:\path\to\ffmpeg\bin\ffmpeg.exe"

print("torch version:", torch.__version__)
print("cuda available:", torch.cuda.is_available())
print("cuda device count:", torch.cuda.device_count())
print("cuda version:", torch.version.cuda)
# 自动选择 GPU/CPU
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# OpenCC 繁体转简体
cc = OpenCC('t2s')

# 加载 Whisper 模型（medium）
MODEL_NAME = WHISPER_MODEL
print(f"加载 Whisper 模型 {MODEL_NAME} 到 {DEVICE} ...")
model = whisper.load_model(MODEL_NAME, device=DEVICE)


def add_content(input_csv: str, output_csv: str, eval_csv: str = "whisper_eval.csv"):
    """
    使用 Whisper 对 audio_path 列音频转文本，生成 content 列
    content 列放在 bvid 列后，同时写入模型耗时与原始识别结果到评估 CSV
    """
    # 创建输出文件夹
    Path(output_csv).parent.mkdir(parents=True, exist_ok=True)
    tmp_csv = str(output_csv) + ".tmp"

    # 项目根目录（相对路径 CSV 转绝对路径用）
    PROJECT_ROOT = Path(__file__).parent.parent

    with open(input_csv, "r", encoding="utf-8-sig", newline="") as f_in, \
         open(tmp_csv, "w", encoding="utf-8-sig", newline="") as f_out, \
         open(eval_csv, "a", encoding="utf-8-sig", newline="") as f_eval:

        reader = csv.DictReader(f_in)
        if not reader.fieldnames:
            raise ValueError("CSV 没有字段头")

        if "bvid" not in reader.fieldnames or "audio_path" not in reader.fieldnames:
            raise ValueError("CSV 必须包含 bvid 和 audio_path 列 (请先执行 add_audio)")

        # 构造新字段顺序：content 紧跟 bvid
        new_fields = []
        for f in reader.fieldnames:
            new_fields.append(f)
            if f == "bvid":
                new_fields.append("content")

        writer = csv.DictWriter(f_out, fieldnames=new_fields)
        writer.writeheader()

        # 评估 CSV 表头
        eval_writer = csv.writer(f_eval)
        if os.path.getsize(eval_csv) == 0:
            eval_writer.writerow(["文件名", "耗时(s)", "原始识别结果", "简体结果", "长度(原始)", "长度(简体)"])

        for row in tqdm(reader, desc="[add_content] Whisper 转写进度"):
            audio_rel_path = row.get("audio_path", "").replace("\\", "/")  # CSV 中的相对路径
            audio_abs_path = PROJECT_ROOT / audio_rel_path  # 拼成绝对路径
            bvid = row.get("bvid", "").strip()
            content = ""
            original_text = ""

            # 🔹 调试输出
            print(f"[DEBUG] {bvid} -> audio_rel_path: {audio_rel_path}")
            print(f"[DEBUG] {bvid} -> audio_abs_path: {audio_abs_path}")
            print(f"[DEBUG] {bvid} -> exists: {audio_abs_path.exists()}")

            if audio_rel_path and audio_abs_path.exists():
                try:
                    start_time = time.time()
                    result = model.transcribe(str(audio_abs_path), language="zh")
                    elapsed = round(time.time() - start_time, 2)
                    original_text = result.get("text", "")
                    content = cc.convert(original_text)
                    print(f"{bvid}: 转写完成, 耗时 {elapsed}s, 字数 {len(content)}")
                except Exception as e:
                    print(f"{bvid}: 转写失败 -> {e}")
                    content = ""
                    elapsed = 0
            else:
                print(f"{bvid}: audio_path 不存在 -> {audio_abs_path}")
                elapsed = 0

            # 写入 pipeline CSV
            row["content"] = content
            writer.writerow(row)

            # 写入评估 CSV
            eval_writer.writerow([
                bvid,
                elapsed,
                original_text,
                content,
                len(original_text),
                len(content)
            ])

    # 安全覆盖输出
    os.replace(tmp_csv, output_csv)
    print(f"✅ [add_content] content 列已生成，保存到 {output_csv}")
    print(f"✅ Whisper 模型评估结果已写入 {eval_csv}")
