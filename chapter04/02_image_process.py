"""任务4：选择图片和处理方式，观察原图与灰度图。"""
import gradio as gr
from PIL import ImageOps


def process(image, mode):
    # Gradio 按 inputs 的先后顺序传入图片和选项。
    if image is None:
        raise gr.Error("请先上传一张图片。")
    # 先统一为 RGB，避免不同图片颜色模式造成比较困难。
    image = image.convert("RGB")
    if mode == "灰度图":
        # 转为灰度后仍有不同亮度，不是只剩黑和白。
        return ImageOps.grayscale(image)
    return image


demo = gr.Interface(
    fn=process,
    inputs=[
        gr.Image(type="pil", label="上传一张彩色图片"),
        gr.Radio(["灰度图", "保持原图"], value="灰度图",
                 label="选择处理方式"),
    ],
    # 使用无损 PNG，避免界面默认压缩影响像素与颜色对照。
    outputs=gr.Image(label="处理结果", format="png"),
    title="图片处理实验",
    description="选择图片和处理方式，点击提交，比较处理前后的变化。",
)

if __name__ == "__main__":
    demo.launch()
