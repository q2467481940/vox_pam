import time

import numpy as np
import soundfile as sf
import torch
from voxcpm import VoxCPM

MODEL_DIR = "/root/VoxCPM/pretrained_models/VoxCPM2"
OUTPUT = "/root/VoxCPM/test_streaming_voxcpm2.wav"

model = VoxCPM.from_pretrained(MODEL_DIR, load_denoiser=False)
sample_rate = model.tts_model.sample_rate

text = "你好，这是 VoxCPM2 的流式语音合成测试。现在会一边生成音频块，一边写入 WAV 文件。"

start = time.time()
chunk_count = 0
total_samples = 0
first_chunk_time = None

with sf.SoundFile(OUTPUT, mode="w", samplerate=sample_rate, channels=1, subtype="PCM_16") as f:
    for chunk in model.generate_streaming(
        text=text,
        cfg_value=2.0,
        inference_timesteps=10,
    ):
        if first_chunk_time is None:
            first_chunk_time = time.time() - start
        chunk = np.asarray(chunk, dtype=np.float32).reshape(-1)
        f.write(chunk)
        chunk_count += 1
        total_samples += len(chunk)
        print(f"chunk={chunk_count}, samples={len(chunk)}, total_sec={total_samples / sample_rate:.2f}")

total_time = time.time() - start
print(f"torch={torch.__version__}, cuda={torch.cuda.is_available()}")
print(f"sample_rate={sample_rate}")
print(f"chunks={chunk_count}")
print(f"audio_sec={total_samples / sample_rate:.2f}")
print(f"first_chunk_sec={first_chunk_time:.2f}" if first_chunk_time is not None else "first_chunk_sec=None")
print(f"total_time_sec={total_time:.2f}")
print(f"saved={OUTPUT}")
