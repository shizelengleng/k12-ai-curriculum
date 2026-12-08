"""教师课前执行：下载并核验模型参数和预处理流程。"""
from pathlib import Path
import torch
from PIL import Image
from torchvision.models import resnet18, ResNet18_Weights


def main():
    weights = ResNet18_Weights.DEFAULT
    print("正在下载或读取模型参数，请等待完成。")
    model = resnet18(weights=weights).eval()
    # 用空白图片检查输入输出形状，不把结果作为识别质量评价。
    image = Image.new("RGB", (224, 224), "white")
    x = weights.transforms()(image).unsqueeze(0)
    with torch.inference_mode():
        result = model(x)
    if tuple(result.shape) != (1, len(weights.meta["categories"])):
        raise RuntimeError("模型输出形状异常，请检查依赖版本。")
    print("模型加载与一次推理成功。缓存目录：")
    print(Path(torch.hub.get_dir()) / "checkpoints")
    print("请在同一电脑、同一用户环境中运行图像分类程序。")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        raise SystemExit(f"模型准备失败：{error}") from error
