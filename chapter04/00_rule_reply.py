"""活动一备用程序：不联网，直接观察关键词应答。"""

def local_reply(text):
    # 同一用途可以设置多个关键词；满足任意一个就返回回答。
    if any(word in text for word in ("实验步骤", "实验怎么做")):
        return "先上传图片，再点击提交，最后比较处理前后的变化。"
    if "你好" in text:
        return "你好，我是课堂语音助手小课。"
    if "语音识别" in text:
        return "语音识别把声音变成文字，并不等于已经理解了意思。"
    return "我收到你的文字了，但还没有设置相应的回答规则。"


if __name__ == "__main__":
    print("输入问题并按回车；输入 /exit 结束。")
    while True:
        try:
            text = input("你：").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if text == "/exit":
            break
        if text:
            print("小课：", local_reply(text))
