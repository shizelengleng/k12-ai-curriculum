# -*- coding: utf-8 -*-
"""assistant.py —— 本地语音助手（第四章 任务1）
结构：录音 → 识别(云端) → 应答(规则/大模型) → 合成 → 播放，循环
运行：先复制 config.example.ini 为 config.ini 并填入密钥，再 python assistant.py
"""
import base64
import configparser
import os
import subprocess
import urllib.parse
import wave
from datetime import datetime

import requests
import sounddevice as sd

BASE = os.path.dirname(os.path.abspath(__file__))
RATE, CHANNELS, DURATION = 16000, 1, 5   # 本例使用 16kHz、单声道、16bit；5秒为课堂录音时长
WAV = os.path.join(BASE, "my_voice.wav")  # 我说的话
MP3 = os.path.join(BASE, "reply.mp3")     # 助手的回答
ASR_URL = "https://vop.baidu.com/pro_api"      # 短语音识别极速版
TTS_URL = "https://tsn.baidu.com/text2audio"   # 短文本在线合成

# ========== 准备段：读配置、换 token ==========

def load_config():
    """从 config.ini 读密钥和应答模式——密钥只存本地文件，绝不写进代码"""
    cp = configparser.ConfigParser()
    config_path = os.path.join(BASE, "config.ini")
    if not os.path.isfile(config_path):
        raise SystemExit("请先复制 config.example.ini 为 config.ini，再填写本地密钥。")
    cp.read(config_path, encoding="utf-8")
    if not cp.has_section("baidu") or any(
        not cp.get("baidu", key, fallback="").strip()
        for key in ("app_id", "api_key", "secret_key")
    ):
        raise SystemExit("请在 config.ini 的 [baidu] 段填写 app_id、api_key、secret_key。")
    mode = cp.get("reply", "mode", fallback="rule").strip().lower()
    if mode not in ("rule", "llm"):       # 非法值回退规则模式
        mode = "rule"
    return (cp["baidu"]["app_id"].strip(), cp["baidu"]["api_key"].strip(),
            cp["baidu"]["secret_key"].strip(), mode,
            cp.get("llm", "api_key", fallback="").strip(),
            cp.get("llm", "model", fallback="deepseek-chat").strip())

def get_token(api_key, secret_key):
    """向鉴权服务提交密钥，获取接口调用所需的访问 token"""
    r = requests.get("https://aip.baidubce.com/oauth/2.0/token",
                     params={"grant_type": "client_credentials",
                             "client_id": api_key,
                             "client_secret": secret_key}, timeout=10)
    data = r.json()
    if "access_token" not in data:
        raise RuntimeError(f"换取 token 失败，检查 config.ini：{data}")
    return data["access_token"]

# ========== 第1段：录音（录的时候就按接口要的格式） ==========

def record():
    print(f"● 录音中 {DURATION} 秒，请开始说话……")
    audio = sd.rec(int(DURATION * RATE), samplerate=RATE,
                   channels=CHANNELS, dtype="int16")
    sd.wait()
    with wave.open(WAV, "wb") as w:
        w.setnchannels(CHANNELS)
        w.setsampwidth(2)                  # 16bit = 2字节
        w.setframerate(RATE)
        w.writeframes(audio.tobytes())

# ========== 第2段：语音识别（向云端提交录音，读取返回文字） ==========

def recognize(token):
    speech = open(WAV, "rb").read()
    payload = {"format": "wav", "rate": RATE, "channel": CHANNELS,
               "token": token, "cuid": "classroom", "dev_pid": 80001,
               "len": len(speech),         # 原始字节数，不是base64后的长度
               "speech": base64.b64encode(speech).decode()}
    data = requests.post(ASR_URL, json=payload, timeout=15).json()
    if data.get("err_no") != 0:
        print("  识别接口报错：", data)
        return ""
    return data["result"][0]               # result数组取第1个最优候选

# ========== 第3段：应答逻辑（你的"AI大脑"：本地规则 或 大模型） ==========

def local_reply(text):
    """规则机(mode=rule，默认)：关键词匹配，离线稳定，只会背规则不会规划"""
    if any(k in text for k in ("你好", "您好", "在吗")):
        return "你好，我是课堂语音助手小课，很高兴认识你。"
    if ("你是谁" in text) or ("叫什么" in text):
        return "我是你们亲手搭起来的语音助手小课，目前靠规则回答问题。"
    if "几点" in text:
        return f"现在是 {datetime.now().strftime('%H点%M分')}。"
    if "星期" in text:
        return f"今天是星期{'一二三四五六日'[datetime.now().weekday()]}。"
    if ("再见" in text) or ("拜拜" in text):
        return "再见，期待你下次来提问。"
    if "天气" in text:
        return "我还不会联网查天气，这是我的短板，以后你们来升级我。"
    return f"我听到的是「{text}」，可是这条规则我还没学会。"

def llm_reply(text, llm_key, model):
    """大模型应答(mode=llm，默认DeepSeek，OpenAI兼容)：失败返回None由调度退回规则。
    换其他兼容接口(通义/Kimi/Ollama)只改url、model和config里的api_key"""
    payload = {"model": model, "messages": [
        {"role": "system",
         "content": "你是课堂语音助手小课，回答口语化、不超过60字，因为会被语音播报。"},
        {"role": "user", "content": text}]}
    try:
        r = requests.post("https://api.deepseek.com/chat/completions",
                          headers={"Authorization": f"Bearer {llm_key}"},
                          json=payload, timeout=20)
        data = r.json()
        if data.get("choices"):            # 回答在choices[0].message.content
            return data["choices"][0]["message"]["content"].strip()
        print("  大模型接口返回：", data)
    except Exception as e:
        print("  大模型调用异常：", e)
    return None

def get_reply(text, mode, llm_key, model):
    """应答调度：rule走规则、llm走大模型，任何失败都退回规则——两种大脑一个入口
    规则模式直接应答；大模型不可用时回退到规则模式。"""
    if mode == "llm":
        if not llm_key:
            print("  （config.ini 未填 DeepSeek 密钥，本次用本地规则）")
        else:
            answer = llm_reply(text, llm_key, model)
            if answer:
                return answer
            print("  （大模型不可用，本次退回本地规则）")
    return local_reply(text)

# 第4段：语音合成；检查 Content-Type 是否为音频

def tts(text, token, spd=5):
    tex = urllib.parse.quote(urllib.parse.quote(text, safe=""), safe="")
    body = f"tex={tex}&lan=zh&cuid=classroom&ctp=1&tok={token}&aue=3&spd={spd}"
    r = requests.post(TTS_URL, data=body.encode(),
                      headers={"Content-Type": "application/x-www-form-urlencoded"},
                      timeout=15)
    if r.headers.get("Content-Type", "").startswith("audio"):
        open(MP3, "wb").write(r.content)
        return True
    print("  合成失败，服务端返回：", r.text)
    return False

# ========== 第5段：播放（ffmpeg转wav后系统播放；没ffmpeg就直接打开mp3） ==========

def play():
    try:
        wav = os.path.join(BASE, "reply.wav")
        subprocess.run(["ffmpeg", "-y", "-i", MP3, "-ar", str(RATE), "-ac", "1", wav],
                       check=True, capture_output=True)
        import winsound
        winsound.PlaySound(wav, winsound.SND_FILENAME)   # 播完才继续
    except Exception:
        os.startfile(MP3)

# ========== 主循环：听 → 想 → 说 ==========

def main():
    app_id, api_key, secret_key, mode, llm_key, model = load_config()
    token = get_token(api_key, secret_key)
    print(f"token 就绪 | 应答模式：{mode}（config.ini可切rule/llm）| Ctrl+C 退出")
    print(f"每轮录音 {DURATION} 秒 | 按回车开始\n")
    while True:
        try:
            input("【回车】开始这一轮对话 > ")
        except (KeyboardInterrupt, EOFError):
            print("\n助手已下班，再见。")
            break
        record()                                     # ① 听
        text = recognize(token)
        print("  识别结果：", text or "（空）")
        if not text:
            print("  没听清，按回车重来。\n")
            continue
        reply = get_reply(text, mode, llm_key, model)  # ② 想
        print("  助手回答：", reply)
        if tts(reply, token):                        # ③ 说
            play()
        print()

if __name__ == "__main__":
    main()
