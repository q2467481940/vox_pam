# VoxCPM2 流式语音合成使用文档

## 服务地址

服务端默认监听：

```text
http://服务器IP:8810
```

本机测试：

```text
http://127.0.0.1:8810
```

健康检查：

```http
GET /health
```

查询可用固定音色：

```http
GET /voices
```

当前可用 `voice_id`：

```text
female_soft
reference_speaker
example
test
```

## 重要说明

外网客户端不要传本机音频路径，例如 Windows 的 `C:\xxx\ref.wav`。

如果要固定音色，直接传服务端预置的：

```json
"voice_id": "female_soft"
```

`voice_id` 用来固定音色，`control_instruction` 用来控制情绪、语气、语速。

## 最常用请求体

```json
{
  "text": "太好了，今天终于成功了！",
  "control_instruction": "用开心、兴奋的语气说",
  "voice_id": "female_soft"
}
```

## PowerShell 客户端用法

注意：命令必须写成一行，`--control-instruction` 后面必须紧跟参数。

```powershell
python voxcpm2_stream_client.py --text "太好了，今天终于成功了！" --control-instruction "用开心、兴奋的语气说" --voice-id female_soft
```

指定服务器地址：

```powershell
python voxcpm2_stream_client.py --url "http://服务器IP:8810/tts/stream" --text "太好了，今天终于成功了！" --control-instruction "用开心、兴奋的语气说" --voice-id female_soft
```

指定输出文件：

```powershell
python voxcpm2_stream_client.py --url "http://服务器IP:8810/tts/stream" --text "太好了，今天终于成功了！" --control-instruction "用开心、兴奋的语气说" --voice-id female_soft --output happy.wav
```

## 多种情绪示例

开心兴奋：

```powershell
python voxcpm2_stream_client.py --text "太好了，今天终于成功了！" --control-instruction "用开心、兴奋的语气说" --voice-id female_soft
```

温柔安慰：

```powershell
python voxcpm2_stream_client.py --text "别担心，我会一直陪着你，我们慢慢来。" --control-instruction "温柔安慰的语气，轻声细语，情绪稳定" --voice-id female_soft
```

悲伤低落：

```powershell
python voxcpm2_stream_client.py --text "我真的有点难过，不过没关系，明天会好起来的。" --control-instruction "悲伤、低落，语速慢，声音轻一点" --voice-id female_soft
```

正式播报：

```powershell
python voxcpm2_stream_client.py --text "请大家注意，系统将在十分钟后开始维护。" --control-instruction "正式播报风格，清晰稳重，语速中等" --voice-id female_soft
```

活泼主持：

```powershell
python voxcpm2_stream_client.py --text "嘿，准备好了吗？我们马上就要开始今天的挑战了！" --control-instruction "活泼、有活力，像主持人一样热情" --voice-id female_soft
```

## HTTP 接口

接口：

```http
POST /tts/stream
```

请求体字段：

| 字段 | 必填 | 说明 |
|---|---|---|
| `text` | 是 | 要合成的文本 |
| `control_instruction` | 否 | 情绪、语气、语速、风格描述 |
| `voice_id` | 否 | 服务端预置固定音色 |
| `cfg_value` | 否 | 默认 `2.0` |
| `inference_timesteps` | 否 | 默认 `10` |
| `normalize` | 否 | 默认 `true` |
| `denoise` | 否 | 默认 `false` |

返回格式：

```text
pcm_s16le, 48000Hz, mono
```

服务端返回的是 PCM 音频流，不会自动保存文件。客户端需要自己保存成 wav 或直接播放。

## curl 示例

```bash
curl -X POST "http://服务器IP:8810/tts/stream" \
  -H "Content-Type: application/json" \
  -d '{"text":"太好了，今天终于成功了！","control_instruction":"用开心、兴奋的语气说","voice_id":"female_soft"}' \
  --output output.pcm
```

如果需要 wav，建议使用 Python 客户端保存。

## 常见报错

### expected one argument

错误示例：

```powershell
python voxcpm2_stream_client.py --text "太好了" --control-instruction
```

原因：`--control-instruction` 后面没有跟参数。

正确写法：

```powershell
python voxcpm2_stream_client.py --text "太好了" --control-instruction "用开心、兴奋的语气说" --voice-id female_soft
```

### unrecognized arguments: --voice-id

原因：本地 Windows 里的 `voxcpm2_stream_client.py` 不是最新版。

需要把服务端新版客户端文件复制到本地：

```text
/root/VoxCPM/voxcpm2_stream_client.py
```

新版客户端支持：

```text
--voice-id
```

### 音色不固定

原因：没有传 `voice_id` 或 `reference_wav_path`。

外网推荐传：

```text
--voice-id female_soft
```

### 外网不能传 reference_wav_path

`reference_wav_path` 是服务端路径，不是客户端本机路径。

外网固定音色请用：

```json
"voice_id": "female_soft"
```

## 服务端启动

```bash
source /usr/local/miniconda3/etc/profile.d/conda.sh
conda activate voxcpm2
bash /root/VoxCPM/start_stream_server.sh
```

默认监听：

```text
0.0.0.0:8810
```
