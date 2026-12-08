"""任务5：使用本地缓存的 ResNet-18 比较图片分类结果。"""
from pathlib import Path
import gradio as gr
import torch
from torchvision.models import resnet18, ResNet18_Weights

# 第一步：确定模型参数和缓存路径，课堂不临时下载参数。
weights = ResNet18_Weights.DEFAULT
model_file = weights.url.rsplit("/", 1)[-1]
checkpoint = Path(torch.hub.get_dir()) / "checkpoints" / model_file
if not checkpoint.exists():
    raise SystemExit("没有模型参数。请先运行 python prepare_model.py。")

# 第二步：构建网络，加载参数，切换到推理模式。
model = resnet18(weights=None)
state = torch.load(checkpoint, map_location="cpu", weights_only=True)
model.load_state_dict(state)
model.eval()
preprocess = weights.transforms()  # 与预训练模型配套的图片预处理。
labels = weights.meta["categories"]  # 内置英文类别，无须另下载标签。


def predict(image):
    if image is None:
        raise gr.Error("请先上传一张以单个物体为主的照片。")
    # 把图片转为模型要求的张量，并增加表示图片批次的维度。
    x = preprocess(image.convert("RGB")).unsqueeze(0)
    # 只作推理，不计算训练时所需的梯度。
    with torch.inference_mode():
        scores = model(x)[0].softmax(dim=0)
    # 只呈现得分最高的三个类别。
    values, indices = scores.topk(3)
    return {labels[int(i)]: float(v) for v, i in zip(values, indices)}


demo = gr.Interface(
    fn=predict,
    inputs=gr.Image(type="pil", label="上传一张主体清楚的照片"),
    outputs=gr.Label(num_top_classes=3, label="得分最高的三个类别"),
    title="图像分类观察",
    description="比较完整照片和裁剪照片。模型得分不是准确率。",
)

if __name__ == "__main__":
    demo.launch()
