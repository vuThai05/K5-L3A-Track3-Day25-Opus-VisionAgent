"""Ca biên của submission/converter.py và replay trace probe (như grader: sai số <= 1.5)."""
import json
from pathlib import Path

import pytest

from lab25.parsing import extract_raw_box
from run_lab import load_converter

SUB = Path(__file__).resolve().parent.parent / "submission"


def converter(scale, order):
    conv = load_converter(SUB)
    conv.INFERRED_SCALE, conv.INFERRED_ORDER = scale, order
    return conv


@pytest.mark.parametrize("scale,order,raw,expected", [
    ("norm1000", "xyxy", [300, 400, 100, 200], [100, 200, 300, 400]),      # góc đảo
    ("norm1000", "xyxy", [-20, 10, 1020, 500], [0, 10, 1000, 500]),        # ngoài biên
    ("norm1000", "yxyx", [400, 300, 200, 100], [100, 200, 300, 400]),      # đảo trục + đảo góc
    ("relative01", "xyxy", [1.2, 0.4, 0.1, -0.1], [100, 0, 1000, 400]),
    ("absolute_pixels", "xyxy", [192, 192, 64, 96], [100, 200, 300, 400]),  # ảnh 640x480
    ("absolute_pixels", "yxyx", [96, 64, 999, 192], [100, 200, 300, 1000]),
])
def test_edge_cases(scale, order, raw, expected):
    out = converter(scale, order).to_standard_box(raw, 640, 480)
    assert out == pytest.approx(expected, abs=0.6)
    assert all(isinstance(v, float) for v in out)


def test_refuses_until_convention_is_declared():
    with pytest.raises(NotImplementedError):
        converter(None, None).to_standard_box([1, 2, 3, 4], 640, 480)


def test_probe_traces_replay_to_recorded_boxes():
    probe_path, trace_path = SUB / "convention_probe.json", SUB / "raw_traces.jsonl"
    conv = load_converter(SUB)
    if not (probe_path.exists() and trace_path.exists() and conv.INFERRED_SCALE):
        pytest.skip("chưa có probe thật hoặc chưa khai báo quy ước")
    probe = json.loads(probe_path.read_text(encoding="utf-8"))
    traces = {t["trace_id"]: t for t in map(json.loads, trace_path.read_text(encoding="utf-8").splitlines())}
    assert (probe["inferred_scale"], probe["inferred_order"]) == (conv.INFERRED_SCALE, conv.INFERRED_ORDER)
    assert len(probe["images"]) == 3
    for image in probe["images"]:
        raw = extract_raw_box(traces[image["trace_id"]]["raw_response"])
        assert raw == image["raw_box"], image["image_id"]
        if raw is None:
            assert image["converted_box_norm1000"] is None
            continue
        replayed = conv.to_standard_box(raw, image["img_w"], image["img_h"])
        assert replayed == pytest.approx(image["converted_box_norm1000"], abs=1.5), image["image_id"]
