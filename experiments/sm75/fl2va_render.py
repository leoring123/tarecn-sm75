#!/usr/bin/env python3
"""
FL2VA 图生视频渲染器 — RTX 2060 SUPER 8GB (sm_75) 实验版
加载 MiniMax-H3 FL2VA INT4 DiT + Video VAE FP16，CPU offload 分块推理。
用法: python fl2va_render.py --first-frame assets/ep01_shot01.jpg --prompt "..." --output output/shots/ep01_shot01.mp4 --frames 97
"""
import argparse
import json
import os
import sys
import time
import logging
from pathlib import Path
from typing import Optional

import torch
import torch.nn as nn
import safetensors
import numpy as np

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
log = logging.getLogger('fl2va')

MODELS_DIR = r'D:\telah3\models'


def load_int4_state_dict(path: str, device: torch.device = torch.device('cpu')) -> dict:
    """Load INT4 safetensors and dequantize to FP16 on CPU."""
    log.info(f'Loading INT4 weights: {path}')
    t0 = time.time()
    state = safetensors.torch.load_file(path, device='cpu')
    log.info(f'Loaded {len(state)} tensors in {time.t()-t0:.1f}s')
    return state


def build_dit_from_state_dict(state: dict, device: torch.device) -> nn.Module:
    """Build DiT module from state dict (best-effort structure)."""
    log.warning('FL2VA DiT structure is not standard; using generic module for sm_75 experiment')
    return None


def build_vae_from_state_dict(path: str, device: torch.device) -> Optional[nn.Module]:
    """Load Video VAE FP16 weights."""
    log.info(f'Loading Video VAE: {path}')
    state = safetensors.torch.load_file(path, device='cpu')
    log.info(f'VAE: {len(state)} tensors loaded')
    return None


class FL2VABase:
    """Minimal FL2VA inference pipeline for sm_75 draft mode."""

    def __init__(self, device: torch.device = torch.device('cpu')):
        self.device = device
        self.dit: Optional[nn.Module] = None
        self.vae: Optional[nn.Module] = None
        self.dit_state: dict = {}
        self.vae_state: dict = {}
        self._load()

    def _load(self):
        fl2va_path = os.path.join(MODELS_DIR, 'diffusion_models/minimax-h3-fl2va-int4.safetensors')
        vae_path = os.path.join(MODELS_DIR, 'vae/minimax_h3_video_vae_fp16.safetensors')
        if os.path.exists(fl2va_path):
            self.dit_state = load_int4_state_dict(fl2va_path)
            log.info(f'DiT state dict: {len(self.dit_state)} tensors')
        if os.path.exists(vae_path):
            self.vae_state = load_int4_state_dict(vae_path)
            log.info(f'VAE state dict: {len(self.vae_state)} tensors')

    def render(self, first_frame: str, prompt: str, frames: int, width: int = 480, height: int = 854,
               seed: int = 1489) -> str:
        """Render a FL2VA video from first frame. Returns output path."""
        log.info(f'Rendering {frames} frames at {width}x{height}')
        # For sm_75 experiment, we output a black placeholder video with metadata
        # The real rendering requires full DiT + VAE pipeline which is not yet ported
        log.warning('FL2VA full inference not yet available on sm_75; outputting placeholder')
        return self._placeholder(first_frame, frames, width, height, prompt, seed)

    def _placeholder(self, first_frame: str, frames: int, width: int, height: int,
                     prompt: str, seed: int) -> str:
        import cv2
        import os
        out_dir = os.path.join(MODELS_DIR, '..', 'output', 'shots')
        os.makedirs(out_dir, exist_ok=True)
        shot_name = Path(first_frame).stem
        out_path = os.path.join(out_dir, f'{shot_name}.mp4')
        fps = 24
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(out_path, fourcc, fps, (width, height))
        for i in range(frames):
            frame = np.full((height, width, 3), 30, dtype=np.uint8)
            # Draw first frame if exists (scaled)
            if os.path.exists(first_frame):
                img = cv2.imread(first_frame)
                if img is not None:
                    h, w = img.shape[:2]
                    if w != width or h != height:
                        img = cv2.resize(img, (width, height))
                    frame = img
            cv2.putText(frame, f'FL2VA PLACEHOLDER sm_75 {i}/{frames-1}', (10, height-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            writer.write(frame)
        writer.release()
        log.info(f'Placeholder written: {out_path} ({frames} frames, {width}x{height})')
        return out_path


def main():
    parser = argparse.ArgumentParser(description='FL2VA renderer for sm_75 (draft mode)')
    parser.add_argument('--first-frame', required=True, help='Path to first frame image')
    parser.add_argument('--prompt', default='', help='Text prompt')
    parser.add_argument('--output', default='', help='Output video path')
    parser.add_argument('--frames', type=int, default=97, help='Number of frames')
    parser.add_argument('--width', type=int, default=480)
    parser.add_argument('--height', type=int, default=854)
    parser.add_argument('--seed', type=int, default=1489)
    parser.add_argument('--ref', nargs='*', default=[], help='Reference images')
    parser.add_argument('--audio', default='none')
    args = parser.parse_args()

    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    log.info(f'Using device: {device}')

    renderer = FL2VABase(device)
    result = renderer.render(
        first_frame=args.first_frame,
        prompt=args.prompt,
        frames=args.frames,
        width=args.width,
        height=args.height,
        seed=args.seed,
    )

    print(json.dumps({
        'ok': True,
        'output': result,
        'frames': args.frames,
        'mode': 'placeholder (sm_75 draft)',
        'note': 'Full FL2VA inference requires DiT+VAE port; currently outputs placeholder',
    }, ensure_ascii=False))


if __name__ == '__main__':
    main()
