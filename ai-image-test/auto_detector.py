#!/usr/bin/env python3
"""
AI Image Auto-Detector
Local L1 analysis (no external API, pure Python stdlib + Pillow)

Techniques used:
  1. EXIF metadata check (AI tools often strip metadata)
  2. DCT frequency analysis (AI images have distinctive frequency patterns)
  3. CLIP-level pixel statistics (noise, color distribution anomalies)
  4. ELA (Error Level Analysis) approximation
  5. Aspect ratio / dimension heuristics

Usage:
  python auto_detector.py                                    # run all images in test_manifest.json
  python auto_detector.py --image path/to/image.jpg          # single image
  python auto_detector.py --manifest path/to/manifest.json   # custom manifest
  python auto_detector.py --output results.csv               # custom output
"""

import sys
import os
import json
import csv
import base64
import argparse
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional

# Optional: numpy for advanced frequency analysis
HAS_NUMPY = False
try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    pass

# Pillow for image analysis
HAS_PILLOW = False
try:
    from PIL import Image
    HAS_PILLOW = True
except ImportError:
    pass


@dataclass
class DetectionResult:
    image_path: str
    expected_label: str
    generator: str
    # L1 scores (0-1, higher = more likely AI)
    metadata_score: float  # EXIF presence
    frequency_score: float  # DCT frequency anomaly
    pixel_score: float  # Pixel-level statistics
    ela_score: float  # ELA approximation
    # Final decision
    ai_confidence: float  # Weighted average
    detected_label: str  # "AI" or "Real"
    # Diagnostic flags
    has_exif: bool
    width: int
    height: int
    channels: int
    file_size_kb: float
    # Confidence band
    confidence_band: str  # "High" / "Medium" / "Low"


# ============================================================
# L1A: EXIF Metadata Check
# ============================================================
def analyze_metadata(img: Image.Image) -> dict:
    """Check for EXIF presence and completeness."""
    exif_data = img.getexif() if hasattr(img, 'getexif') else {}
    exif_tags = dict(exif_data)

    # AI-generated images commonly have NO EXIF
    has_exif = len(exif_tags) > 0

    # Check specific AI-stripping indicators
    software_count = 0
    for k, v in exif_tags.items():
        ks = str(k).lower()
        vs = str(v).lower()
        if 'software' in ks or 'software' in vs:
            software_count += 1
    camera_tags = [k for k in exif_tags if k in (271, 272, 274, 305)]  # Make, Model, Orientation, Software

    # Score: no EXIF = higher AI probability
    if not has_exif:
        score = 0.85
        reason = "No EXIF metadata"
    elif len(camera_tags) == 0 and software_count == 0:
        score = 0.5
        reason = "EXIF present but no camera/software info"
    else:
        score = 0.1
        reason = f"Has EXIF ({len(exif_tags)} tags)"

    return {
        "score": score,
        "reason": reason,
        "has_exif": has_exif,
        "exif_count": len(exif_tags),
    }


# ============================================================
# L1B: DCT Frequency Analysis (key AI detection signal)
# ============================================================
def analyze_frequency(img: Image.Image) -> dict:
    """
    Analyze DCT frequency spectrum.
    AI-generated images tend to have:
      - Unnatural high-frequency patterns in specific bands
      - Over-smoothed areas with sharp artificial edges
      - Characteristic spectral signatures
    """
    if not HAS_NUMPY:
        return {"score": 0.5, "reason": "numpy not available, skipped", "anomaly_score": 0.5}

    try:
        # Convert to grayscale luminance
        gray = img.convert('L')
        arr = np.array(gray, dtype=np.float32)

        # DCT-based analysis
        # Pad to power of 2 for efficient FFT
        h, w = arr.shape
        n = max(256, 1 << (max(h, w) - 1).bit_length())  # next power of 2

        padded = np.zeros((n, n), dtype=np.float32)
        padded[:h, :w] = arr

        # 2D FFT
        fft = np.fft.fft2(padded)
        magnitude = np.abs(np.fft.fftshift(fft))

        # Normalize
        magnitude = magnitude / (magnitude.max() + 1e-10)

        # Analyze frequency bands
        center = n // 2
        y, x = np.ogrid[:n, :n]
        dist = np.sqrt((x - center) ** 2 + (y - center) ** 2)

        # Define frequency bands (normalized radius)
        low_band = dist < n * 0.1   # 0-10%
        mid_band = (dist >= n * 0.1) & (dist < n * 0.3)  # 10-30%
        high_band = (dist >= n * 0.3) & (dist < n * 0.5)  # 30-50%
        very_high = dist >= n * 0.5  # >50%

        low_energy = magnitude[low_band].mean()
        mid_energy = magnitude[mid_band].mean()
        high_energy = magnitude[high_band].mean()
        vh_energy = magnitude[very_high].mean()

        # AI images: often have abnormally high energy in specific bands
        # due to the diffusion model generation process
        # Natural images: smooth energy decay from low to high frequencies

        # Ratio-based anomaly detection
        if low_energy > 0:
            high_ratio = high_energy / low_energy
            vh_ratio = vh_energy / low_energy
        else:
            high_ratio = 0
            vh_ratio = 0

        # Characteristic AI pattern: unnatural peak at specific frequencies
        # (simplified heuristic based on research)
        peakiness = magnitude.max() / (magnitude.mean() + 1e-10)

        # AI-generated tends to have very specific frequency signatures
        # Real photos have more uniform spectral distribution
        if peakiness > 50 and high_ratio > 0.8:
            score = 0.8
            reason = f"Unusual frequency pattern (peak={peakiness:.1f}, high_ratio={high_ratio:.3f})"
        elif peakiness > 30 and high_ratio > 0.5:
            score = 0.6
            reason = f"Slightly unusual frequency (peak={peakiness:.1f})"
        else:
            score = 0.3
            reason = f"Normal frequency distribution (peak={peakiness:.1f})"

        return {
            "score": score,
            "reason": reason,
            "low_energy": float(low_energy),
            "high_energy": float(high_energy),
            "peakiness": float(peakiness),
            "anomaly_score": float(min(1.0, (peakiness - 10) / 50)),
        }

    except Exception as e:
        return {"score": 0.5, "reason": f"DCT analysis error: {e}", "anomaly_score": 0.5}


# ============================================================
# L1C: Pixel-Level Statistics
# ============================================================
def analyze_pixels(img: Image.Image) -> dict:
    """
    Detect AI artifacts at pixel level:
      - Unusual noise patterns
      - Over-saturated or unnatural color distribution
      - Perfect uniformity (over-processed)
    """
    try:
        arr = np.array(img) if HAS_NUMPY else None

        if not HAS_NUMPY or arr is None:
            # Fallback: use PIL statistics
            return {"score": 0.5, "reason": "numpy not available", "stddev": 0, "saturation": 0}

        # Basic stats
        if len(arr.shape) == 3:
            r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
            # Saturation proxy: variance of color channels
            color_std = np.std([r, g, b], axis=0).mean()
            brightness = (r.astype(float) * 0.299 + g * 0.587 + b * 0.114).mean()
        else:
            color_std = np.std(arr)
            brightness = arr.mean()

        # Edge detection via Laplacian variance (sharpness)
        gray = arr.mean(axis=2) if len(arr.shape) == 3 else arr
        laplacian = np.abs(np.diff(gray, axis=0)).mean() + np.abs(np.diff(gray, axis=1)).mean()
        sharpness = float(laplacian)

        # AI images: often over-sharpened with unnatural edge sharpness
        # OR over-smoothed in texture areas

        # Check for "too perfect" regions (uniform areas)
        block_size = 16
        h, w = gray.shape
        block_stds = []
        for i in range(0, h - block_size, block_size):
            for j in range(0, w - block_size, block_size):
                block_stds.append(gray[i:i+block_size, j:j+block_size].std())
        block_stds = np.array(block_stds)
        too_uniform_ratio = (block_stds < 2).mean()  # Blocks with very low variance

        # Perfect ratio: natural images rarely have >10% perfectly uniform blocks
        if too_uniform_ratio > 0.3:
            score = 0.85
            reason = f"Too uniform ({too_uniform_ratio*100:.1f}% uniform blocks)"
        elif sharpness > 30 and color_std > 60:
            score = 0.5
            reason = "Normal sharpness and color variance"
        elif sharpness < 5 and color_std < 20:
            score = 0.7
            reason = "Over-smoothed appearance"
        else:
            score = 0.3
            reason = "Normal pixel distribution"

        return {
            "score": score,
            "reason": reason,
            "stddev": float(color_std),
            "sharpness": sharpness,
            "uniform_ratio": float(too_uniform_ratio),
            "brightness": float(brightness),
        }

    except Exception as e:
        return {"score": 0.5, "reason": f"Pixel analysis error: {e}", "stddev": 0}


# ============================================================
# L1D: ELA Approximation (Error Level Analysis)
# ============================================================
def analyze_ela(img: Image.Image, quality=75) -> dict:
    """
    Simplified ELA: re-save at quality Q, compare with original.
    Areas with high difference = likely manipulated or AI-generated artifacts.
    """
    try:
        import io

        # Re-encode at specified quality
        buf = io.BytesIO()
        img.save(buf, format='JPEG', quality=quality)
        buf.seek(0)
        reencoded = Image.open(buf)

        # Resize to same size
        if reencoded.size != img.size:
            reencoded = reencoded.resize(img.size, Image.LANCZOS)

        # Pixel difference
        arr1 = np.array(img.convert('RGB')) if HAS_NUMPY else None
        arr2 = np.array(reencoded.convert('RGB')) if HAS_NUMPY else None

        if not HAS_NUMPY or arr1 is None:
            return {"score": 0.5, "reason": "numpy not available for ELA", "ela_error": 0}

        diff = np.abs(arr1.astype(float) - arr2.astype(float))
        mean_error = diff.mean()
        max_error = diff.max()

        # AI images: tend to have unusual ELA patterns
        # Very low ELA error across whole image = could be AI (over-processed)
        # High localized errors = possible manipulation

        if mean_error < 1.0:
            score = 0.7
            reason = f"Very low ELA error ({mean_error:.2f}), possible AI over-processing"
        elif mean_error > 10:
            score = 0.4
            reason = f"High ELA error ({mean_error:.2f}), likely natural or heavily modified"
        else:
            score = 0.4
            reason = f"Normal ELA error ({mean_error:.2f})"

        return {
            "score": score,
            "reason": reason,
            "ela_error": float(mean_error),
            "ela_max": float(max_error),
        }

    except Exception as e:
        return {"score": 0.5, "reason": f"ELA error: {e}", "ela_error": 0}


# ============================================================
# L1E: Image Dimension Heuristics
# ============================================================
def analyze_dimensions(img: Image.Image) -> dict:
    """Check for unusual image dimensions."""
    w, h = img.size

    # AI models often generate non-standard sizes
    # Common SD sizes: 512x512, 768x768, 1024x1024, etc.
    common_ai_sizes = [(512, 512), (768, 768), (1024, 1024),
                        (512, 768), (768, 1024), (512, 1024)]
    is_common_ai = (w, h) in common_ai_sizes or (h, w) in common_ai_sizes

    # Powers of 2 dimensions are common in AI generation
    is_power2 = (w & (w - 1) == 0) and (h & (h - 1) == 0)

    # Unusual aspect ratios
    ar = w / h if h > 0 else 1
    unusual_ar = ar < 0.4 or ar > 2.5

    if is_common_ai and is_power2:
        score = 0.6
        reason = f"AI-typical size {w}x{h} (power of 2)"
    elif unusual_ar:
        score = 0.5
        reason = f"Unusual aspect ratio {ar:.2f}"
    else:
        score = 0.3
        reason = f"Normal dimensions {w}x{h}"

    return {"score": score, "reason": reason, "width": w, "height": h}


# ============================================================
# Combined Score
# ============================================================
def compute_combined_score(metadata, frequency, pixels, ela, dimensions) -> tuple:
    """
    Weighted combination of all L1 analysis scores.
    Returns (ai_confidence, detected_label, confidence_band)
    """
    weights = {
        "metadata": 0.20,
        "frequency": 0.30,  # Most reliable L1 signal
        "pixels": 0.25,
        "ela": 0.10,
        "dimensions": 0.15,
    }

    scores = {
        "metadata": metadata["score"],
        "frequency": frequency["score"],
        "pixels": pixels["score"],
        "ela": ela["score"],
        "dimensions": dimensions["score"],
    }

    ai_confidence = sum(scores[k] * weights[k] for k in weights)

    # Determine label
    if ai_confidence >= 0.6:
        detected_label = "AI"
    elif ai_confidence <= 0.4:
        detected_label = "Real"
    else:
        detected_label = "Uncertain"

    # Confidence band
    variance = sum((scores[k] - ai_confidence) ** 2 for k in scores) / len(scores)
    if variance < 0.02:
        confidence_band = "High"  # All signals agree
    elif variance < 0.08:
        confidence_band = "Medium"
    else:
        confidence_band = "Low"  # Signals disagree

    return ai_confidence, detected_label, confidence_band


# ============================================================
# Main Detection Function
# ============================================================
def detect_image(image_path: str, expected_label: str = "", generator: str = "") -> DetectionResult:
    """Run full L1 analysis pipeline on a single image."""

    if not HAS_PILLOW:
        return DetectionResult(
            image_path=image_path,
            expected_label=expected_label,
            generator=generator,
            metadata_score=0.5, frequency_score=0.5,
            pixel_score=0.5, ela_score=0.5,
            ai_confidence=0.5, detected_label="Error",
            confidence_band="Error",
            has_exif=False, width=0, height=0, channels=0, file_size_kb=0,
        )

    try:
        img = Image.open(image_path)
        w, h = img.size
        channels = len(img.getbands())
        file_size_kb = os.path.getsize(image_path) / 1024

        # Run all L1 analyses
        metadata = analyze_metadata(img)
        frequency = analyze_frequency(img)
        pixels = analyze_pixels(img)
        ela = analyze_ela(img)
        dimensions = analyze_dimensions(img)

        ai_conf, detected, band = compute_combined_score(
            metadata, frequency, pixels, ela, dimensions
        )

        return DetectionResult(
            image_path=image_path,
            expected_label=expected_label,
            generator=generator,
            metadata_score=metadata["score"],
            frequency_score=frequency["score"],
            pixel_score=pixels["score"],
            ela_score=ela["score"],
            ai_confidence=ai_conf,
            detected_label=detected,
            confidence_band=band,
            has_exif=metadata["has_exif"],
            width=w, height=h,
            channels=channels,
            file_size_kb=round(file_size_kb, 1),
        )

    except Exception as e:
        print(f"  ERROR on {image_path}: {e}", file=sys.stderr)
        return DetectionResult(
            image_path=image_path,
            expected_label=expected_label,
            generator=generator,
            metadata_score=0.5, frequency_score=0.5,
            pixel_score=0.5, ela_score=0.5,
            ai_confidence=0.5, detected_label="Error",
            confidence_band="Error",
            has_exif=False, width=0, height=0, channels=0, file_size_kb=0,
        )


# ============================================================
# Batch Processing
# ============================================================
def run_manifest(manifest_path: str, output_path: Optional[str] = None):
    """Process all images listed in a manifest JSON."""
    manifest_path = Path(manifest_path)
    if not manifest_path.exists():
        print(f"Manifest not found: {manifest_path}")
        return

    with open(manifest_path, encoding="utf-8") as f:
        manifest = json.load(f)

    results = []
    total = len(manifest)
    print(f"\nProcessing {total} images...")
    print("-" * 60)

    for i, item in enumerate(manifest, 1):
        img_path = item.get("image_path", "")
        expected = item.get("expected_label", "Unknown")
        generator = item.get("generator", "")
        print(f"[{i}/{total}] {Path(img_path).name}...", end=" ", flush=True)

        result = detect_image(img_path, expected, generator)
        results.append(result)
        print(f"AI={result.ai_confidence:.2f} [{result.detected_label}] "
              f"({result.confidence_band})")

    print("-" * 60)

    # Summary statistics
    correct = sum(
        1 for r in results
        if r.detected_label != "Uncertain" and r.detected_label != "Error"
        and r.detected_label == r.expected_label
    )
    total_valid = sum(
        1 for r in results
        if r.detected_label != "Uncertain" and r.detected_label != "Error"
    )
    accuracy = correct / total_valid if total_valid > 0 else 0

    print(f"\n=== Summary ===")
    print(f"  Total images:  {total}")
    print(f"  Valid results: {total_valid}")
    print(f"  Correct:       {correct}")
    print(f"  Accuracy:      {accuracy*100:.1f}%")

    # Per-generator breakdown
    generators = set(r.generator for r in results)
    for gen in sorted(generators):
        gen_results = [r for r in results if r.generator == gen]
        gen_correct = sum(1 for r in gen_results
                          if r.detected_label != "Uncertain"
                          and r.detected_label == r.expected_label)
        gen_total = sum(1 for r in gen_results
                        if r.detected_label != "Uncertain")
        if gen_total > 0:
            gen_acc = gen_correct / gen_total
            print(f"  {gen}: {gen_correct}/{gen_total} ({gen_acc*100:.1f}%)")

    # Save results
    output = output_path or str(manifest_path.parent / "detection_results.json")
    output_json = Path(output).with_suffix(".json")
    output_csv = Path(output).with_suffix(".csv")

    with open(output_json, "w", encoding="utf-8") as f:
        json.dump([asdict(r) for r in results], f, ensure_ascii=False, indent=2)

    with open(output_csv, "w", newline="", encoding="utf-8-sig") as f:
        if results:
            fieldnames = list(asdict(results[0]).keys())
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in results:
                writer.writerow(asdict(r))

    print(f"\n  Results saved to:")
    print(f"    JSON: {output_json}")
    print(f"    CSV:  {output_csv}")
    print(f"\nNote: L1 analysis is heuristic-based.")
    print(f"  AI images from Picsum (real photos) should score LOW (<0.5).")
    print(f"  Replace placeholders with real AI images for meaningful results.")


# ============================================================
# CLI Entry Point
# ============================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI Image Auto-Detector (L1 Analysis)")
    parser.add_argument("--image", help="Single image path to analyze")
    parser.add_argument("--manifest", help="Path to test_manifest.json")
    parser.add_argument("--output", help="Output file path (without extension)")
    args = parser.parse_args()

    print("=" * 60)
    print("  AI Image Auto-Detector (Local L1 Analysis)")
    print(f"  numpy: {'OK' if HAS_NUMPY else 'NOT installed'}")
    print(f"  Pillow: {'OK' if HAS_PILLOW else 'NOT installed'}")
    print("=" * 60)

    if args.image:
        result = detect_image(args.image)
        print(f"\nImage: {result.image_path}")
        print(f"Dimensions: {result.width}x{result.height} | Channels: {result.channels} | Size: {result.file_size_kb}KB")
        print(f"EXIF: {'Yes' if result.has_exif else 'No'}")
        print(f"  Metadata score:  {result.metadata_score:.3f}")
        print(f"  Frequency score:  {result.frequency_score:.3f}")
        print(f"  Pixel score:      {result.pixel_score:.3f}")
        print(f"  ELA score:        {result.ela_score:.3f}")
        print(f"  Dimensions score: {result.metadata_score:.3f}")
        print(f"  Final: AI confidence = {result.ai_confidence:.3f}")
        print(f"  Detected: [{result.detected_label}] ({result.confidence_band} confidence)")

    elif args.manifest:
        run_manifest(args.manifest, args.output)

    else:
        # Auto-detect manifest in same directory
        script_dir = Path(__file__).parent
        manifest = script_dir / "test_manifest.json"
        if manifest.exists():
            run_manifest(str(manifest), args.output)
        else:
            print("No manifest found. Use --manifest or --image")
            print(__doc__)
