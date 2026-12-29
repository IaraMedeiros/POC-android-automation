from pathlib import Path
from typing import Any

import cv2
import numpy as np


def analyze_screenshot(path: str | Path, dark_threshold: int = 12) -> dict[str, Any]:
    image = cv2.imread(str(path))
    if image is None:
        raise ValueError(f"Could not read screenshot: {path}")
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    dark_ratio = float(np.count_nonzero(gray <= dark_threshold) / gray.size)
    return {
        "width": int(gray.shape[1]),
        "height": int(gray.shape[0]),
        "mean_brightness": float(np.mean(gray)),
        "dark_pixel_ratio": dark_ratio,
        "potential_black_screen": dark_ratio >= 0.97,
    }