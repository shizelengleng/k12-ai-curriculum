"""从独立克隆运行真实 Gradio 服务和 API，不调用云端或录音设备。"""
from pathlib import Path
import importlib.util
import json
import socket
import sys

from PIL import Image
from gradio_client import Client, handle_file

root = (Path(sys.argv[1]).resolve() if len(sys.argv) > 1
        else Path(__file__).resolve().parent.parent / 'chapter04')
results = []

def load(name):
    path = root / name
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def client_for(module):
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    module.demo.launch(server_name='127.0.0.1', server_port=port,
                       prevent_thread_lock=True, inbrowser=False, quiet=True)
    return Client(f'http://127.0.0.1:{port}', verbose=False)

rule = load('00_rule_reply.py')
assert rule.local_reply('实验步骤') == rule.local_reply('实验怎么做')
results.append('离线规则应答：通过')

module = load('01_add_reading.py')
try:
    client = client_for(module)
    assert client.predict(2, 3, api_name='/predict') == 5
    try:
        client.predict(None, 3, api_name='/predict')
    except Exception as error:
        assert '请先填写两个数字' in str(error), str(error)
    else:
        raise AssertionError('空输入未报错')
    results.append('加法真实 HTTP API 与空输入提示：通过')
finally:
    module.demo.close()

module = load('02_image_process.py')
try:
    client = client_for(module)
    source = root / 'samples' / 'colors.png'
    output = client.predict(handle_file(str(source)), '灰度图', api_name='/predict')
    with Image.open(output).convert('RGB') as img:
        assert all(r == g == b for r, g, b in img.getdata())
    output = client.predict(handle_file(str(source)), '保持原图', api_name='/predict')
    with Image.open(source).convert('RGB') as original, Image.open(output).convert('RGB') as actual:
        assert original.size == actual.size
        assert original.tobytes() == actual.tobytes()
    try:
        client.predict(None, '灰度图', api_name='/predict')
    except Exception as error:
        assert '请先上传一张图片' in str(error), str(error)
    else:
        raise AssertionError('空图片未报错')
    results.append('图片上传、灰度、保持原图及空输入真实 HTTP API：通过')
finally:
    module.demo.close()

module = load('03_image_classify.py')
try:
    client = client_for(module)
    output = client.predict(handle_file(str(source)), api_name='/predict')
    assert len(output['confidences']) == 3, output
    results.append('ResNet-18 缓存加载及前三类真实 HTTP API：通过（不评价准确率）')
finally:
    module.demo.close()

# 只核验依赖、配置提示和应答分支，不触碰真实录音、播音或云接口。
module = load('speech-lab/assistant.py')
assert '课堂' in module.local_reply('你好')
assert module.get_reply('你好', 'llm', '', '') == module.local_reply('你好')
try:
    module.load_config()
except SystemExit as error:
    assert 'config.example.ini' in str(error)
else:
    raise AssertionError('空克隆不应有本地密钥配置')
results.append('语音依赖导入、缺配置提示、规则应答与无密钥回退：通过')
print(json.dumps(results, ensure_ascii=False, indent=2), flush=True)
