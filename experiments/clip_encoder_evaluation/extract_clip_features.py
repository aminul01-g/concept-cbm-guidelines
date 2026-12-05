"""Session 36a — extract CLIP ViT-B/16 (openai) features: Derm7pt pool + PH2.

Licence-clean encoder substitution attempt for the DermLIP licence blocker.
Extraction order is explicit: pool = primary_splits.csv row order; PH2 = PH2_dataset.txt row order.
"""
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import open_clip
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
t0 = time.time()
torch.set_num_threads(4)

model, _, preprocess = open_clip.create_model_and_transforms("ViT-B-16", pretrained="openai", force_quick_gelu=True)
model.eval()
print(f"model loaded in {time.time()-t0:.1f}s", flush=True)

def encode(paths):
    feats = []
    for i in range(0, len(paths), 32):
        batch = torch.stack([preprocess(Image.open(p).convert("RGB")) for p in paths[i:i+32]])
        with torch.no_grad():
            f = model.encode_image(batch)
        feats.append(f.cpu().numpy().astype(np.float32))
        if (i // 32) % 5 == 0:
            print(f"  {min(i+32, len(paths))}/{len(paths)} ({time.time()-t0:.0f}s)", flush=True)
    return np.vstack(feats)

splits = pd.read_csv(ROOT / "data/manifests/primary_splits.csv")
derm_paths = [ROOT / "data/Derm7pt/release_v0/images" / d for d in splits["derm"]]
assert all(p.exists() for p in derm_paths), "missing derm image(s)"
X_pool = encode(derm_paths)
print("pool", X_pool.shape, flush=True)

names = []
for line in (ROOT / "data/PH2/mirror/PH2_dataset.txt").read_text().splitlines():
    parts = [p.strip() for p in line.replace("||", "|").split("|")]
    if parts and parts[0] == "":
        parts = parts[1:]
    if parts and parts[-1] == "":
        parts = parts[:-1]
    if len(parts) >= 9 and parts[0].startswith("IMD"):
        names.append(parts[0])
assert len(names) == 200, len(names)
ph2_paths = [ROOT / "data/PH2/mirror/images" / f"{n}.jpg" for n in names]
missing = [p for p in ph2_paths if not p.exists()]
assert not missing, missing[:5]
X_ph2 = encode(ph2_paths)
print("ph2", X_ph2.shape, flush=True)

np.savez(OUT / "clip_pool534.npz", X=X_pool, y=splits["y"].to_numpy(),
         c=splits[[c for c in splits.columns if c.endswith("_lvl")]].to_numpy(),
         encoder=np.array("open_clip ViT-B-16 openai"),
         licence=np.array("CLIP openai weights: permissive use (verify via open_clip registry); code MIT"))
np.savez(OUT / "clip_ph2_200.npz", X=X_ph2, names=np.array(names),
         encoder=np.array("open_clip ViT-B-16 openai"),
         licence=np.array("CLIP openai weights: permissive use (verify via open_clip registry); code MIT"))
print(f"done in {time.time()-t0:.1f}s -> {OUT}")
