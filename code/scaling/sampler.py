"""Generic cached batch sampler; a real LLM callback can be plugged in later."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Callable, Sequence


def _key(prompt: str, n: int, temperature: float, top_p: float) -> str:
    raw = json.dumps([prompt, n, temperature, top_p], ensure_ascii=False).encode()
    return hashlib.sha256(raw).hexdigest()


def sample_with_cache(
    prompts: Sequence[str], *, n: int, generator: Callable[[str, int, float, float], list[str]],
    cache_dir: str | Path, temperature: float = 0.8, top_p: float = 0.95,
    deduplicate: bool = False,
) -> list[list[str]]:
    cache = Path(cache_dir)
    cache.mkdir(parents=True, exist_ok=True)
    output = []
    for prompt in prompts:
        path = cache / f"{_key(prompt, n, temperature, top_p)}.json"
        if path.exists():
            samples = json.loads(path.read_text(encoding="utf-8"))
        else:
            samples = generator(prompt, n, temperature, top_p)
            path.write_text(json.dumps(samples, ensure_ascii=False, indent=2), encoding="utf-8")
        if deduplicate:
            samples = list(dict.fromkeys(samples))
        output.append(samples)
    return output

