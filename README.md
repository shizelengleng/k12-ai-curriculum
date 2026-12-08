# 中小学人工智能课程

面向中小学人工智能教学与师范生教学设计的示例代码。目前收录第四章“能力提升——从技术实验到科创活动”，后续章节可按目录继续补充。

代码用于支持观察、解释、修改与教学设计。课堂条件按普通电脑、常见电子设备，以及能够阅读短 Python 程序的基础考虑。

## 从哪里开始

- [第四章程序入口与运行说明](chapter04/README.md)：规则应答、Gradio 界面、图像处理与分类、语音助手。
- [教学示例与活动建议](chapter04/docs/教学示例与活动建议.md)：三个活动与九个任务的代码对应关系。
- [常见问题与排查](chapter04/docs/常见问题与排查.md)：安装、模型、麦克风、接口与播放。
- [网络图片来源](chapter04/docs/图片来源与使用建议.md)：只提供链接，未下载网络图片。

## 本地使用

建议使用 Python 3.10 或 3.11。下载仓库或用 Git 克隆后，在仓库根目录打开 PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
cd chapter04
..\.venv\Scripts\python.exe 00_rule_reply.py
```

该规则示例不需要第三方依赖、网络或密钥。其余程序按第四章说明逐项安装。

## 目录

```text
chapter04/
  00_rule_reply.py           离线文字规则应答
  01_add_reading.py          函数与界面对应
  02_image_process.py        彩色与灰度比较
  prepare_model.py          课前准备 ResNet-18
  03_image_classify.py       本地模型图像分类
  requirements-ui.txt       轻量界面与图片处理依赖
  requirements.txt          包含分类模型的完整依赖
  samples/colors.png        自制颜色与亮度素材
  speech-lab/               语音助手及空白示例配置
  docs/                     教学说明、排查与系统图
```

## 使用边界

规则匹配不等于语言理解，灰度变换不等于机器学习，模型得分不等于准确率。语音助手中的 rule 仅表示应答使用本地规则；语音识别与合成仍调用联网服务。机器人活动提供教学案例和系统图，暂未包含特定器材的驱动程序。

仓库不包含课件原件、Word 草稿、模型权重、录音或真实密钥。模型通过 torchvision 的正式下载渠道准备；第三方依赖与模型的使用条件以其各自说明为准。

## 验证情况

已检查 Python 语法、规则应答逻辑及灰度转换逻辑。尚未完成 Gradio 浏览器界面、模型下载与推理、麦克风和云端语音服务的整套联调，授课前请在实际电脑按说明预检。
