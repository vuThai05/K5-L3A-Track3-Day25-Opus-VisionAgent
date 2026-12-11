"""Bước 6 — Visual overlay: Gold box (xanh lá) + Predicted box (đỏ)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

GOLD_COLOR = (0, 200, 0)
PRED_COLOR = (230, 0, 0)


def norm1000_to_pixels(box, img_w: int, img_h: int) -> list[int]:
    """[xmin, ymin, xmax, ymax] 0–1000 -> pixel của ảnh kích thước (img_w, img_h)."""
    x1, y1, x2, y2 = map(float, box)
    px1 = max(0, min(img_w, int(round(x1 * img_w / 1000.0))))
    py1 = max(0, min(img_h, int(round(y1 * img_h / 1000.0))))
    px2 = max(0, min(img_w, int(round(x2 * img_w / 1000.0))))
    py2 = max(0, min(img_h, int(round(y2 * img_h / 1000.0))))
    return [min(px1, px2), min(py1, py2), max(px1, px2), max(py1, py2)]


def draw_overlay(image_path, gold_box, pred_box, out_path, caption: str = "") -> Path:
    """Vẽ gold (xanh lá) và pred (đỏ) lên ảnh gốc, lưu PNG vào out_path.

    - gold_box / pred_box: box 0–1000 hoặc None (bỏ qua box None).
    - Độ dày nét tỉ lệ với kích thước ảnh (≥ 3 px), có nhãn "GOLD"/"PRED".
    - caption (tuỳ chọn) in ở góc trên trái trên nền đen.
    """
    with Image.open(image_path) as raw_im:
        im = ImageOps.exif_transpose(raw_im).convert("RGB")
    w, h = im.size
    draw = ImageDraw.Draw(im)
    line_w = max(3, int(round(min(w, h) / 150.0)))
    font = ImageFont.load_default()

    def _draw_box(box, color, label: str) -> None:
        if not box or len(box) != 4:
            return
        x1, y1, x2, y2 = norm1000_to_pixels(box, w, h)
        rx1 = max(0, min(w - 1, x1))
        ry1 = max(0, min(h - 1, y1))
        rx2 = max(rx1, min(w - 1, x2))
        ry2 = max(ry1, min(h - 1, y2))
        draw.rectangle([rx1, ry1, rx2, ry2], outline=color, width=line_w)
        tb = draw.textbbox((0, 0), label, font=font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        ly = ry1 - th - 4 if ry1 >= th + 4 else min(h - th - 4, ry1 + line_w)
        ly = max(0, ly)
        draw.rectangle([rx1, ly, min(w - 1, rx1 + tw + 6), min(h - 1, ly + th + 4)], fill=color)
        draw.text((rx1 + 3, ly + 2), label, fill=(255, 255, 255), font=font)

    _draw_box(gold_box, GOLD_COLOR, "GOLD")
    _draw_box(pred_box, PRED_COLOR, "PRED")

    if caption:
        tb = draw.textbbox((0, 0), caption, font=font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        draw.rectangle([0, 0, min(w - 1, tw + 12), min(h - 1, th + 10)], fill=(0, 0, 0))
        draw.text((6, 4), caption, fill=(255, 255, 255), font=font)

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, format="PNG")
    return out_path
