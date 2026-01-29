# 一个处理数据的管道

## 概述

> 从 B 站下载视频，并生成可直接入库的 CSV / SQL 数据，字段如下：
>
> - `bvid`：视频唯一标识
> - `title`：视频标题
> - `ctime`：发布时间
> - `duration`：视频时长
> - `views`：播放量
> - `audio_url`：音频文件路径
> - `video_url`：视频文件路径
> - `poster`：封面文件路径
> - `slug`：标题转拼音（URL-friendly）
> - `content`：音频转文本（可选纠错）

## 背景

从 B 站某些博主合集爬取的数据，需要处理成能直接入库（SQL）的形式：

1. 确保 CSV 完整字段与数据库字段匹配
2. 支持断点续传，不重复下载或处理
3. 音频与视频分开存储，并记录相对路径
4. 后续可用于全文搜索或自然语言处理

## 目的

爬虫（下载数据、存储字段到`csv`）、数据处理（音频裁减、`csv`加字段、音频转文本）相分离。构造能直接入库的`SQL`数据。

- 将爬虫和数据处理解耦

- 保持 CSV 可追溯性，原始爬虫文件作为参考

- 形成 pipeline 风格处理流程，支持每一步独立运行

- 最终生成可直接导入数据库的数据

## 步骤：

### 一、爬虫

- 下载视频和音频

- CSV 字段：`title, bvid, ctime, duration, views, audio_url, video_url`

- 支持断点续爬
- CSV文件名一般为：`20260128_bilibili.csv`

### 二、封面列和数据添加

利用爬虫生成的文件中的`bvid`构造封面（`poster`）的存储地址：类似`static/images/poster/202601/20260128-{bvid}.webp`.

- 在原CSV文档的`bvid`后增加`poster`列
- 放在`bvid`列之后；也就是：`title, bvid, poster, ctime, duration, views, audio_url, video_url`
- 原地更新`csv`文件；

### 三、Slug列和数据添加

- 利用`pypinyin`将`title`转为拼音，生成`URL-friendly`的`slug`

- 放在`title`列之后；也就是：`title, slug, bvid, poster, ctime, duration, views, audio_url, video_url`

- 原地更新`csv`文件

### 四、音频地址列和数据添加

- 音频文件路径类似`poster`路径——`static/audios/202601/20260128-{bvid}.webp`
- 放在`poster`列之后：`title, slug, bvid, poster, audio_path, ctime, duration, views, audio_url, video_url`
- 原地更新`csv`文件

### 五、音频转文本数据列添加

- 音频文件转文本，需要用到`whisper`，一般用`meidum`的识别准确率就很高了。

- `csv`文档需要新建的列`content`，将`whisper`产出的（简写）内容，写入到`csv`，放在`bvid`列之后：`title, slug, bvid, content, poster, audio_path, ctime, duration, views, audio_url, video_url`

- 原地更新`csv`文件

- whisper需要使用ffmpeg进行转写：

  ```python
  import os
  os.environ["IMAGEIO_FFMPEG_EXE"] = r"E:\path\to\ffmpeg\bin\ffmpeg.exe"
  
  ```

### 六、文本纠错

文本纠错，根据`whisper`生成的简体文章内容：

- 分段落
- 段落前顶两格
- 修正文中的错别字
- 不要更改原文内容

### 七、数据入库

通过清洗的`csv`文档，根据字段进行入库处理。

## 项目结构

### 一、结构

```bash
bilibili_pipeline/
│
├── README.md
├── requirements.txt          # Python依赖
├── config.py                 # 全局配置（文件夹、日期、模型选择等）
│
├── spiders/                  # 爬虫相关
│   └── bilibili_spider.py    # 已封装的爬虫类
│
├── pipelines/                # 数据处理管道
│   ├── __init__.py
│   ├── add_poster.py         # 添加poster列
│   ├── add_slug.py           # 生成slug列
│   ├── audio_path.py         # 更新音频路径
│   ├── whisper_transcribe.py # 转文本
│   ├── text_correction.py    # 文本纠错
│   └── pipeline_runner.py    # 管道调度器
│
├── utils/                    # 工具函数
│   ├── file_utils.py         # CSV读取/写入、断点续传
│   ├── pinyin_utils.py       # 拼音处理
│   └── log_utils.py          # 日志管理
│
├── audio_files/              # 下载的音频
├── videos/                   # 下载的视频
├── static/
│   ├── images/posters/       # poster存放
│   └── audios/               # 音频存放
│
└── output_csv/               # 管道处理生成的CSV

```

### 二、核心原则

#### 2.1、**独立模块**

每一步（poster/slug/音频路径/转文本/纠错）都是一个独立 Python 文件（函数/类），支持单独运行。

#### 2.2、**断点续传**

每一步都读取 CSV，并只处理未完成的数据。

#### 2.3、**原地更新 CSV**

除了原始爬虫 CSV，其余操作都在新 CSV 文件上做原地修改。

#### 2.4、**流水线执行**

通过 `pipeline_runner.py` 来调度每一步顺序执行。

## 关于pytorch

pytorch如果要用GPU，python版本要是`3.11.15`或者`3.11.16`

### 一、降级版本

将windows中的python版本进行降级

### 二、WSL

### 三、Docker

###  四、使用conda环境

#### 4.1、下载anaconda

##### 4.1.1、安装

##### 4.1.2、查看版本

运行`Anaconda bash`，查看conda版本：

```bash
conda --version
```

查看python版本：

```bash
python --version
```

##### 4.1.3、降级或者升级版本

在`conda`的`base`环境下升级或者降级`Python`，例如：

```bash
conda activate base
conda install python=3.11
```

 注意：

- 可能会影响 base 环境里的其他包，容易出现兼容性问题。
- 不推荐直接改 base，尤其是你已经有很多项目依赖旧 Python。

**稳妥做法**：

新建一个独立的conda环境，指定python版本：

```bash
conda create -n py311_env python=3.11
conda activate py311_env
```

然后在新环境中安装所需包：

```python
pin install openai-whisper
```

#### 4.2、pycharm使用system enviroment

在安装了`anaconda`后，在`项目 -> settings -> Project: xxx -> Python Interpreter -> Add Interpreter -> Conda Environment`，如果出现`Conda executable is not found`，这时候需要手动选择Conda Executable为`D:\Program Files\Anaconda\Scripts\conda.exe` ，如果出现`lateinit property envs_dirs has not been initialized`，可能是安装conda的时候，没有加入到系统环境变量。

##### 4.2.1、解决办法

直接放弃conda环境，改用`System Interpreter`，路径选择在`conda`中的环境就可以。比如：`D:\Program Files\Anaconda\envs\pyenv311\python.exe`

### 五、GPU问题

#### 5.1、查看支持GPU

##### 5.1.1、CTRL+ shift + ESC

性能 -> 左侧看是否有`GPU 0`或者其他。

##### 5.1.2、GPU版本

```bash
nvidia-smi
```

查看右上角的`CUDA Version`，比如我的：`CUDA Version: 12.7`

这就代表电脑支持`GPU`，安装torch的版本就应该为：

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

```

不管 CUDA 是 12.1 / 12.4 / 12.7，**都用**：`https://download.pytorch.org/whl/cu121`

安装之前需要先写在旧版本的torch：

```bash
pip uninstall torch torchvision torchaudio -y
```

查看是否卸载干净：

```bash
pip list | findstr torch
```

命令行验证：

```python
python - << EOF
import torch
print(torch.cuda.is_available())
print(torch.cuda.get_device_name(0))
EOF
```

