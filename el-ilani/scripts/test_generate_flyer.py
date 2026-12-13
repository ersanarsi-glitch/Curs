"""Print-box regression tests for the A5 flyer PDF."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pymupdf

from generate_flyer import BLEED, OX, OY, TRIM_H, TRIM_W, build_pdf

PT_PER_MM = 72.0 / 25.4


def _mm(points: float) -> float:
    return points / PT_PER_MM


def _box(doc: pymupdf.Document, xref: int, key: str) -> list[float]:
    kind, value = doc.xref_get_key(xref, key)
    if kind != "array":
        raise AssertionError(f"{key} is {kind}, expected an explicit PDF rectangle")
    return [float(part) for part in value.strip("[]").split()]


class PrintBoxTests(unittest.TestCase):
    def test_trim_and_bleed_boxes_match_a5(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pdf_path = Path(tmp) / "flyer.pdf"
            build_pdf(pdf_path)
            doc = pymupdf.open(pdf_path)
            page = doc[0]
            trim = _box(doc, page.xref, "TrimBox")
            bleed = _box(doc, page.xref, "BleedBox")
            crop_kind, _crop = doc.xref_get_key(page.xref, "CropBox")

        # Crop marks must stay visible, so CropBox stays at the media box.
        self.assertEqual(crop_kind, "null")
        self.assertAlmostEqual(_mm(trim[2] - trim[0]), 148.0, places=2)
        self.assertAlmostEqual(_mm(trim[3] - trim[1]), 210.0, places=2)
        self.assertAlmostEqual(_mm(bleed[2] - bleed[0]), 154.0, places=2)
        self.assertAlmostEqual(_mm(bleed[3] - bleed[1]), 216.0, places=2)
        self.assertAlmostEqual(trim[0], OX, places=2)
        self.assertAlmostEqual(trim[1], OY, places=2)
        self.assertAlmostEqual(trim[2], OX + TRIM_W, places=2)
        self.assertAlmostEqual(trim[3], OY + TRIM_H, places=2)
        self.assertAlmostEqual(bleed[0], OX - BLEED, places=2)
        self.assertAlmostEqual(bleed[1], OY - BLEED, places=2)
        self.assertAlmostEqual(bleed[2], OX + TRIM_W + BLEED, places=2)
        self.assertAlmostEqual(bleed[3], OY + TRIM_H + BLEED, places=2)


if __name__ == "__main__":
    unittest.main()
