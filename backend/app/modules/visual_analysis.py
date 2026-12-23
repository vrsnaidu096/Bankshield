"""Visual analysis module: safe public-page capture & perceptual/structural similarity.

Designed to run inside the isolated `worker-visual` container (no internal network, no DB secrets).
"""
from typing import Any


def compute_dhash(image_bytes: bytes, hash_size: int = 8) -> str:
    """Compute difference hash (dHash) using OpenCV/NumPy when available."""
    import cv2
    import numpy as np

    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise ValueError("Unable to decode image bytes")
    resized = cv2.resize(img, (hash_size + 1, hash_size), interpolation=cv2.INTER_AREA)
    diff = resized[:, 1:] > resized[:, :-1]
    bits = "".join("1" if b else "0" for b in diff.flatten())
    return f"{int(bits, 2):0{hash_size * hash_size // 4}x}"


def hamming_similarity(hash_a: str, hash_b: str) -> float:
    """Return normalized similarity in [0.0, 1.0] between two equal-length hex hashes."""
    if not hash_a or not hash_b or len(hash_a) != len(hash_b):
        return 0.0
    xor_val = int(hash_a, 16) ^ int(hash_b, 16)
    dist = xor_val.bit_count()
    max_bits = len(hash_a) * 4
    return max(0.0, 1.0 - (dist / max_bits))


def capture_and_compare_safe(url: str, reference_dhash: str | None = None, timeout_ms: int = 8000) -> dict[str, Any]:
    """Safely capture a public webpage in Playwright without form interaction or downloads."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
        context = browser.new_context(
            accept_downloads=False,
            java_script_enabled=True,
            viewport={"width": 1280, "height": 720},
        )
        page = context.new_page()
        # Never submit forms or execute downloads; capture public landing view only
        response = page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
        status_code = response.status if response else None
        title = page.title()
        screenshot_bytes = page.screenshot(full_page=False)
        browser.close()

    cand_hash = compute_dhash(screenshot_bytes)
    sim = hamming_similarity(cand_hash, reference_dhash) if reference_dhash else None
    return {
        "http_status": status_code,
        "page_title": title[:200],
        "perceptual_dhash": cand_hash,
        "visual_similarity": round(sim, 3) if sim is not None else None,
        "isolated_capture": True,
    }
