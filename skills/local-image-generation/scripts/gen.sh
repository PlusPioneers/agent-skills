#!/bin/bash
# usage: gen.sh "<prompt>" <out.png> [seed]   -- one image with Z-Image Turbo via stable-diffusion.cpp (free, local)
# shortcut: one model load per image (~30 s each, ~99 s first), switch to sd-server.exe if batches get large
T=${IMAGE_TOOLS:-/e/image-tools}
"$T/sd/sd-cli.exe" --diffusion-model "$T/models/z_image_turbo-Q4_K.gguf" --vae "$T/models/ae.safetensors" \
  --llm "$T/models/Qwen3-4B-Instruct-2507-Q4_K_M.gguf" -p "$1" --cfg-scale 1.0 --steps 8 \
  --offload-to-cpu --diffusion-fa -W 768 -H 1024 -s "${3:-42}" -o "$2"
