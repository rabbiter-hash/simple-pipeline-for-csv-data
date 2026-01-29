# -*- encoding: utf-8 -*- 
# @Time: 2026/1/28 14:57
# @Author: 、一叶孤城
# @Email: 28104511@qq.com
# @File: pipeline_runner.py
# @IDE: PyCharm
# @Motto: ABC(Always Be Coding)

from pipelines.add_poster import add_poster
from pipelines.add_slug import add_slug
from pipelines.audio_path import update_audio_path
from pipelines.whisper_transcribe import add_content
# from pipelines.text_correction import correct_text
from config import INPUT_CSV, OUTPUT_CSV


def run_pipeline():
    """
    🚀 Bilibili 视频数据处理完整流水线

    数据来源：
    - INPUT_CSV: 原始爬取 CSV（data/bilibili_YYYYMMDD.csv）

    数据输出：
    - OUTPUT_CSV: 每一步处理后更新的 CSV（output_csv/handled_bilibili_YYYYMMDD.csv）

    列新增顺序：
    1️⃣ poster        → 视频封面路径
    2️⃣ slug          → URL-friendly 标题
    3️⃣ audio_path    → 音频文件路径
    4️⃣ content       → Whisper 转写的简体文本
    """

    input_csv = INPUT_CSV
    output_csv = OUTPUT_CSV

    # ==========================
    # 1️⃣ 增加 poster 列
    # 说明：
    # - poster 列放在 bvid 后
    # - 值为 static/images/posters/{YYYYMM}/{YYYYMMDD-bvid}.webp
    # 输入：原始 CSV
    # 输出：增加 poster 列的 CSV
    add_poster(input_csv=input_csv, output_csv=output_csv)

    # ==========================
    # 2️⃣ 增加 slug 列
    # 说明：
    # - slug 列紧跟 title 列
    # - 中文标题转换为拼音，非中文或失败时 fallback 为 bvid
    # 输入：上一步输出的 CSV
    # 输出：增加 slug 列的 CSV
    add_slug(input_csv=output_csv, output_csv=output_csv)

    # ==========================
    # 3️⃣ 增加 audio_path 列
    # 说明：
    # - audio_path 列紧跟 poster 列
    # - 路径格式 static/audios/{YYYYMM}/{GRADE}/{YYYYMMDD-bvid}.mp3
    # 输入：上一步输出的 CSV
    # 输出：增加 audio_path 列的 CSV
    update_audio_path(input_csv=output_csv, output_csv=output_csv)

    # ==========================
    # 4️⃣ Whisper 转写生成 content 列
    # 说明：
    # - content 列紧跟 bvid 列
    # - 使用 audio_path 对应音频
    # - 转写结果写入 content 列，并生成评估 CSV（耗时、原始/简体文本）
    # 输入：上一步输出的 CSV
    # 输出：增加 content 列的 CSV
    add_content(input_csv=output_csv, output_csv=output_csv)

    # ==========================
    # 5️⃣ 可选：文本纠错
    # correct_text(input_csv=output_csv, output_csv=output_csv)


if __name__ == "__main__":
    run_pipeline()
