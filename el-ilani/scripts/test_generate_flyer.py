"""Regression tests for the A5 flyer PDF."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pymupdf

from generate_flyer import BLEED, MARK_MARGIN, TRIM_W, build_pdf

PT_PER_MM = 72.0 / 25.4


def _mm(points: float) -> float:
    return points / PT_PER_MM


class HeroBleedTests(unittest.TestCase):
    def test_hero_covers_trim_and_side_bleed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pdf_path = Path(tmp) / "flyer.pdf"
            build_pdf(pdf_path)
            doc = pymupdf.open(pdf_path)
            page = doc[0]
            images = page.get_image_info()

        self.assertEqual(len(images), 1)
        x0, _y0, x1, _y1 = images[0]["bbox"]
        bleed_left = MARK_MARGIN
        bleed_right = MARK_MARGIN + BLEED + TRIM_W + BLEED
        # Cover placement may extend past the bleed; the clip path hides that.
        # The photo must still reach both bleed edges so trim cannot expose white bars.
        self.assertLessEqual(_mm(x0), _mm(bleed_left) + 0.05)
        self.assertGreaterEqual(_mm(x1), _mm(bleed_right) - 0.05)
        self.assertLessEqual(_mm(x0), 13.0)
        self.assertGreaterEqual(_mm(x1), 13.0 + 148.0)


if __name__ == "__main__":
    unittest.main()
