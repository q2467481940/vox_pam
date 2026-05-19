import argparse
import time
import wave

import requests


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8810/tts/stream")
    parser.add_argument("--text", default="你好，这是 VoxCPM2 流式 HTTP 服务验证。客户端会边接收边写入音频文件。")
    parser.add_argument("--output", default="/root/VoxCPM/client_stream_output.wav")
    parser.add_argument("--control-instruction", default=None)
    parser.add_argument("--voice-id", default=None)
    parser.add_argument("--cfg-value", type=float, default=2.0)
    parser.add_argument("--inference-timesteps", type=int, default=10)
    parser.add_argument("--reference-wav-path", default=None)
    parser.add_argument("--prompt-wav-path", default=None)
    parser.add_argument("--prompt-text", default=None)
    parser.add_argument("--normalize", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--denoise", action=argparse.BooleanOptionalAction, default=False)
    args = parser.parse_args()

    payload = {
        "text": args.text,
        "control_instruction": args.control_instruction,
        "voice_id": args.voice_id,
        "cfg_value": args.cfg_value,
        "inference_timesteps": args.inference_timesteps,
        "reference_wav_path": args.reference_wav_path,
        "prompt_wav_path": args.prompt_wav_path,
        "prompt_text": args.prompt_text,
        "normalize": args.normalize,
        "denoise": args.denoise,
    }
    payload = {k: v for k, v in payload.items() if v is not None}

    start = time.time()
    with requests.post(args.url, json=payload, stream=True, timeout=(10, None)) as resp:
        resp.raise_for_status()
        sample_rate = int(resp.headers.get("X-Sample-Rate", "48000"))
        chunk_count = 0
        total_bytes = 0
        first_chunk_time = None

        with wave.open(args.output, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(sample_rate)

            for chunk in resp.iter_content(chunk_size=8192):
                if not chunk:
                    continue
                if first_chunk_time is None:
                    first_chunk_time = time.time() - start
                wav.writeframes(chunk)
                chunk_count += 1
                total_bytes += len(chunk)
                audio_sec = total_bytes / 2 / sample_rate
                print(f"chunk={chunk_count}, bytes={len(chunk)}, audio_sec={audio_sec:.2f}")

    total_time = time.time() - start
    print(f"sample_rate={sample_rate}")
    print(f"chunks={chunk_count}")
    print(f"audio_sec={total_bytes / 2 / sample_rate:.2f}")
    print(f"first_chunk_sec={first_chunk_time:.2f}" if first_chunk_time is not None else "first_chunk_sec=None")
    print(f"total_time_sec={total_time:.2f}")
    print(f"saved={args.output}")


if __name__ == "__main__":
    main()
