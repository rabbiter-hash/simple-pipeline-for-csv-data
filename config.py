# -*- encoding: utf-8 -*- 
# @Time: 2026/1/28 14:29
# @Author: 一叶孤城
# @Email: 28104511@qq.com
# @File: config.py
# @IDE: PyCharm
# @Motto: ABC(Always Be Coding)

import datetime
import os

# ============================================================
# 基础配置
# ============================================================

GRADE = "high"  # 你音频等级目录
DATE_STR = datetime.datetime.today().strftime("%Y%m%d")
YEAR_MONTH = DATE_STR[:6]  # 用于文件夹命名

# 项目根目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 数据和输出目录
DATA_DIR = os.path.join(BASE_DIR, 'data')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output_csv')

# 原始 CSV
INPUT_CSV = os.path.join(DATA_DIR, f"bilibili_{DATE_STR}.csv")

# 处理后 CSV
OUTPUT_CSV = os.path.join(OUTPUT_DIR, f"handled_bilibili_{DATE_STR}.csv")

# 媒体文件夹
AUDIO_FOLDER = os.path.join(BASE_DIR, 'audio_files')
POSTER_ROOT = os.path.join(BASE_DIR, "static", "images", "posters")
AUDIO_ROOT = os.path.join(BASE_DIR, "static", "audios")

# Whisper 模型
WHISPER_MODEL = "small"
WHISPER_MODEL_DIR = "D:/whisper_cache"  # 可自定义模型缓存路径

# ============================================================
# 模板路径（格式化时传 bvid）
# ============================================================
POSTER_TEMPLATE = os.path.join("static/images/posters", YEAR_MONTH, f"{DATE_STR}-{{bvid}}.webp")
AUDIO_TEMPLATE = os.path.join("static/audios/", YEAR_MONTH, GRADE, f"{DATE_STR}-{{bvid}}.mp3")


