# 第四章：从技术实验到科创活动

程序均为完整文件，包含中文注释。先完成一次已有示例，再修改一处条件、选项或提示，比较结果并说明原因。

## 环境与路径

以下命令从仓库根目录开始，采用独立虚拟环境，不需要激活脚本：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
cd chapter04
```

后续命令均在 `chapter04` 目录执行。如已使用自己的 Python 环境，可将 `..\.venv\Scripts\python.exe` 换成该环境的 `python`。不要把命令提示符或代码块的反引号一起复制。

## 固定版本复现（推荐）

本次验证平台为 Windows x64、Python 3.11.15、CPU。先按上文创建环境并进入 `chapter04`，再安装完整快照：

```powershell
..\.venv\Scripts\python.exe -m pip install -r requirements-win-py311.lock.txt
..\.venv\Scripts\python.exe -m pip check
```

快照固定了直接及间接依赖，并通过 PyTorch CPU 源安装匹配的 torch/torchvision。首次安装与模型准备需要网络，可能下载数百 MB。其他系统或 Python 版本可参考分项依赖文件安装，但尚未在本次验证中覆盖。

## 1. 先观察离线规则应答

```powershell
..\.venv\Scripts\python.exe 00_rule_reply.py
```

依次输入“实验步骤”“实验怎么做”“不用告诉我实验步骤”，观察关键词规则怎样处理同义问法和否定句；输入 `/exit` 结束。修改条件应放在默认 `return` 前面，保存后重新运行。

## 2. 用 Gradio 观察交互

只运行加法与灰度实验，不需要安装 torch：

```powershell
..\.venv\Scripts\python.exe -m pip install -r requirements-ui.txt
..\.venv\Scripts\python.exe 01_add_reading.py
```

将终端显示的本机地址复制到浏览器（通常为 `http://127.0.0.1:7860`，以实际输出为准）。终端保持运行；停止当前程序用 Ctrl+C。

```powershell
..\.venv\Scripts\python.exe 02_image_process.py
```

上传 `samples/colors.png`，分别选择“灰度图”和“保持原图”，每次点击提交后比较。灰度图仍保留亮度层次，不能当成只含黑白的二值图。

`fn` 是处理函数，`inputs` 的顺序对应函数参数，`outputs` 对应返回值。改变选项文字时，检查函数中的字符串判断是否也需要改变。修改脚本后先 Ctrl+C、保存、重新运行，再刷新浏览器。

## 3. 准备并运行图像分类

```powershell
..\.venv\Scripts\python.exe -m pip install -r requirements.txt
..\.venv\Scripts\python.exe prepare_model.py
..\.venv\Scripts\python.exe 03_image_classify.py
```

`prepare_model.py` 首次下载预训练权重，之后读取缓存，并用空白图片检查输出形状。这个检查不代表分类效果好。分类程序只读本地缓存，不在课堂上临时下载；准备与运行必须使用相同电脑、用户和环境。

上传自己拍摄或获准使用的自然物体照片，比较完整图和裁剪图。输出为模型得分最高的三个类别，标签是模型已有的英文类别。`samples/colors.png` 用于灰度实验，不适合作为自然物体分类素材。

## 4. 语音助手

先停止其他示例，然后：

```powershell
cd speech-lab
..\..\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item config.example.ini config.ini
notepad config.ini
```

在本地 `config.ini` 的 `[baidu]` 段填入 AppID、API Key、Secret Key，`[reply]` 保持 `mode = rule`，保存后关闭编辑器。`config.ini` 已被 Git 忽略；`config.example.ini` 必须保持空白。

```powershell
..\..\.venv\Scripts\python.exe assistant.py
```

出现 token 就绪后按回车，看到录音提示再说一句短话；每轮录音约 5 秒。先核对识别文字，再看回答文字，最后检查播报。普通转写接口不能直接用于发音评分。

修改应答规则：停止程序，编辑 `local_reply()`，把新条件放在默认 `return` 前，保存并重启。可选大模型模式在 `[reply]` 改为 `mode = llm`，并在 `[llm]` 填入独立密钥；本例调用 DeepSeek，没有跨轮记忆或自动工具调用。调用不可用时回到规则回答。

语音播放以 Windows 为目标，优先使用 ffmpeg 转换为 WAV，再用系统播放；没有 ffmpeg 时尝试默认 MP3 播放器。其他系统需要适配播放函数。

## 继续阅读

- [教学示例与活动建议](docs/教学示例与活动建议.md)
- [常见问题与排查](docs/常见问题与排查.md)
- [系统图与图片来源](docs/图片来源与使用建议.md)

详细验证证据见 [复现报告](docs/复现报告.md)；云服务需要自行开通相应接口，具体权限与计费以服务商为准。
