import argparse
import os
import re
import threading
from typing import Optional

import numpy as np
import torch
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from voxcpm import VoxCPM


class TTSRequest(BaseModel):
    text: str
    control_instruction: Optional[str] = None
    voice_id: Optional[str] = None
    cfg_value: float = 2.0
    inference_timesteps: int = 10
    prompt_wav_path: Optional[str] = None
    prompt_text: Optional[str] = None
    reference_wav_path: Optional[str] = None
    normalize: bool = True
    denoise: bool = False


app = FastAPI(title="VoxCPM2 Streaming TTS")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

model = None
sample_rate = 48000
generate_lock = threading.Lock()
VOICE_PRESETS = {
    "female_soft": "/root/VoxCPM/female_soft_local.wav",
    "reference_speaker": "/root/VoxCPM/examples/reference_speaker.wav",
    "example": "/root/VoxCPM/examples/example.wav",
    "test": "/root/VoxCPM/test_voxcpm2.wav",
}


def build_final_text(text: str, control_instruction: Optional[str], prompt_text: Optional[str]) -> str:
    if prompt_text:
        return text
    control = (control_instruction or "").strip()
    control = re.sub(r"[()（）]", "", control).strip()
    return f"({control}){text}" if control else text


def resolve_reference_wav_path(req: TTSRequest) -> Optional[str]:
    if req.voice_id:
        reference_wav_path = VOICE_PRESETS.get(req.voice_id)
        if reference_wav_path is None:
            choices = ", ".join(sorted(VOICE_PRESETS))
            raise HTTPException(status_code=400, detail=f"unknown voice_id: {req.voice_id}; choices: {choices}")
        if not os.path.exists(reference_wav_path):
            raise HTTPException(status_code=500, detail=f"voice preset is missing: {req.voice_id}")
        return reference_wav_path
    return req.reference_wav_path


@app.get("/voices")
def voices():
    return {
        name: {"available": os.path.exists(path)}
        for name, path in VOICE_PRESETS.items()
    }


@app.get("/health")
def health():
    return {
        "ok": model is not None,
        "sample_rate": sample_rate,
        "cuda": torch.cuda.is_available(),
        "format": "pcm_s16le_mono",
    }


@app.post("/tts/stream")
def tts_stream(req: TTSRequest):
    if model is None:
        raise HTTPException(status_code=503, detail="model is not loaded")
    text = req.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="text is required")

    final_text = build_final_text(text, req.control_instruction, req.prompt_text)
    reference_wav_path = resolve_reference_wav_path(req)

    def generate_pcm():
        with generate_lock:
            for chunk in model.generate_streaming(
                text=final_text,
                cfg_value=req.cfg_value,
                inference_timesteps=req.inference_timesteps,
                prompt_wav_path=req.prompt_wav_path,
                prompt_text=req.prompt_text,
                reference_wav_path=reference_wav_path,
                normalize=req.normalize,
                denoise=req.denoise,
            ):
                audio = np.asarray(chunk, dtype=np.float32).reshape(-1)
                audio = np.clip(audio, -1.0, 1.0)
                yield (audio * 32767.0).astype("<i2").tobytes()

    return StreamingResponse(
        generate_pcm(),
        media_type="application/octet-stream",
        headers={
            "X-Audio-Format": "pcm_s16le",
            "X-Sample-Rate": str(sample_rate),
            "X-Channels": "1",
        },
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-id", default="/root/VoxCPM/pretrained_models/VoxCPM2")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8810)
    parser.add_argument("--load-denoiser", action="store_true")
    args = parser.parse_args()

    global model, sample_rate
    print(f"Loading VoxCPM2 from {args.model_id}", flush=True)
    model = VoxCPM.from_pretrained(args.model_id, load_denoiser=args.load_denoiser)
    sample_rate = model.tts_model.sample_rate
    print(f"Loaded VoxCPM2, sample_rate={sample_rate}, cuda={torch.cuda.is_available()}", flush=True)
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
