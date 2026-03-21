import argparse
from pathlib import Path

from cv2 import cv2
import numpy as np

import pcacompress


def jpeg_size_bytes(image, quality):
    ok, encoded = cv2.imencode(".jpg", image, [int(cv2.IMWRITE_JPEG_QUALITY), int(quality)])
    if not ok:
        return 0
    return int(encoded.size)


def main():
    parser = argparse.ArgumentParser(description="Benchmark PCA image reconstruction quality vs JPEG size.")
    parser.add_argument("--input-dir", type=Path, required=True, help="Directory with source JPG images.")
    parser.add_argument("--width", type=int, default=600, help="Resize width before benchmarking.")
    parser.add_argument("--height", type=int, default=600, help="Resize height before benchmarking.")
    parser.add_argument("--jpeg-quality", type=int, default=90, help="JPEG quality for size comparison.")
    parser.add_argument("--numpc", type=int, default=None, help="Fixed principal components per channel.")
    parser.add_argument("--ratio", type=float, default=0.25, help="If numpc not set, keep this PCA ratio.")
    args = parser.parse_args()

    files = sorted(args.input_dir.glob("*.jpg"))
    if not files:
        print("No .jpg files found")
        return

    target_size = (args.width, args.height)
    total_psnr = 0.0
    total_orig = 0
    total_pca = 0
    count = 0

    for path in files:
        src = cv2.imread(str(path))
        if src is None:
            continue

        src_resized = cv2.resize(src, target_size)
        src_rgb = cv2.cvtColor(src_resized, cv2.COLOR_BGR2RGB)
        pca_pil = pcacompress.compress2(src_rgb, numpc=args.numpc, ratio=args.ratio)
        pca_bgr = cv2.cvtColor(np.array(pca_pil), cv2.COLOR_RGB2BGR)

        psnr = cv2.PSNR(src_resized, pca_bgr)
        orig_size = jpeg_size_bytes(src_resized, args.jpeg_quality)
        pca_size = jpeg_size_bytes(pca_bgr, args.jpeg_quality)

        total_psnr += psnr
        total_orig += orig_size
        total_pca += pca_size
        count += 1

    if count == 0:
        print("No valid images decoded")
        return

    avg_psnr = total_psnr / count
    avg_orig = total_orig / count
    avg_pca = total_pca / count
    ratio = (avg_pca / avg_orig) if avg_orig else 0

    print(f"Images evaluated      : {count}")
    print(f"Target resolution     : {args.width}x{args.height}")
    print(f"JPEG quality          : {args.jpeg_quality}")
    print(f"numpc                 : {args.numpc}")
    print(f"ratio                 : {args.ratio}")
    print(f"Average PSNR (dB)     : {avg_psnr:.2f}")
    print(f"Avg original JPEG (B) : {avg_orig:.0f}")
    print(f"Avg PCA JPEG (B)      : {avg_pca:.0f}")
    print(f"PCA/Original size     : {ratio:.3f}")


if __name__ == "__main__":
    main()
