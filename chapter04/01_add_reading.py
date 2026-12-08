"""阅读示例：用最短程序认识函数、输入组件和输出组件。"""
import gradio as gr


def add(x, y):
    # 空输入不给出虚假的计算结果，界面会显示这条提示。
    if x is None or y is None:
        raise gr.Error("请先填写两个数字。")
    return x + y


demo = gr.Interface(
    fn=add,  # 按下提交按钮后执行这个函数。
    inputs=[gr.Number(label="第一个数"),
            gr.Number(label="第二个数")],
    outputs=gr.Number(label="两个数的和"),
    title="从函数到界面：加法示例",
    description="填写两个数字，点击提交，观察函数返回的结果。",
)

if __name__ == "__main__":
    demo.launch()  # 默认仅供本机使用，不创建公开分享链接。
