"""
#LARP - Learning AI through Real Projects
Compressing a photo to a handful of colors with K-means clustering

Idea: every pixel is a point in 3D color space (R, G, B).
K-means groups those points into K clusters. Replace every pixel with its
cluster's center and the photo now uses only K colors.

No labels, no "right answer" -> this is unsupervised learning.

Image: scikit-learn's built-in sample photo (china.jpg), so no download needed.
To use your own photo:  python quantize.py path/to/photo.jpg

Run:
    pip install -r requirements.txt
    python quantize.py
"""

import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save figures to files, no window needed
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from sklearn.cluster import KMeans
from sklearn.datasets import load_sample_image

OUT = Path(__file__).parent / "screenshots"
OUT.mkdir(exist_ok=True)
SEED = 42
K_VALUES = [2, 4, 8, 16, 32, 64]
SAMPLE_SIZE = 10_000  # fit on a random subset of pixels for speed


def load_image():
    if len(sys.argv) > 1:
        img = np.array(Image.open(sys.argv[1]).convert("RGB"))
        name = Path(sys.argv[1]).name
    else:
        img = load_sample_image("china.jpg")
        name = "china.jpg (scikit-learn sample)"
    return img, name


def quantize(pixels, k, rng_sample):
    """Fit K-means on a sample of pixels, then map every pixel to its nearest center."""
    km = KMeans(n_clusters=k, n_init=4, random_state=SEED)
    km.fit(rng_sample)
    labels = km.predict(pixels)
    centers = km.cluster_centers_
    return centers, labels


def main():
    img, name = load_image()
    h, w, _ = img.shape

    # 1. Turn the image into a list of pixels: shape (h*w, 3), values scaled to 0-1
    pixels = img.reshape(-1, 3).astype(np.float64) / 255.0
    n_unique = len(np.unique(img.reshape(-1, 3), axis=0))
    print(f"Image: {name}  ({w}x{h} = {h*w:,} pixels)")
    print(f"Original unique colors: {n_unique:,}\n")

    rng = np.random.default_rng(SEED)
    sample = pixels[rng.choice(len(pixels), SAMPLE_SIZE, replace=False)]

    # 2. Run K-means for several values of K and measure the error
    results = {}
    print(f"{'K':>4} | {'colors':>6} | {'avg error':>9} | {'bits/pixel':>10} | {'time':>6}")
    print("-" * 50)
    for k in K_VALUES:
        t0 = time.perf_counter()
        centers, labels = quantize(pixels, k, sample)
        recon = centers[labels]
        # mean squared error per pixel, on the 0-255 scale so it's readable
        mse = np.mean(((recon - pixels) * 255) ** 2)
        bits = int(np.ceil(np.log2(k)))
        results[k] = (centers, labels, mse)
        print(f"{k:>4} | {k:>6} | {mse:>9.1f} | {bits:>4} vs 24 | {time.perf_counter()-t0:>5.2f}s")

    # 3. Real file sizes: original PNG vs 16-color palette PNG
    k_file = 16
    centers, labels, _ = results[k_file]
    orig_path = OUT / "_original.png"
    pal_path = OUT / f"_{k_file}_colors.png"
    Image.fromarray(img).save(orig_path, optimize=True)
    pal_img = Image.fromarray(labels.reshape(h, w).astype(np.uint8), mode="P")
    palette = (centers * 255).round().astype(np.uint8).flatten().tolist()
    pal_img.putpalette(palette + [0] * (768 - len(palette)))
    pal_img.save(pal_path, optimize=True)
    orig_kb = orig_path.stat().st_size / 1024
    pal_kb = pal_path.stat().st_size / 1024
    print(f"\nPNG file size: original {orig_kb:,.0f} KB -> {k_file} colors {pal_kb:,.0f} KB "
          f"({orig_kb / pal_kb:.1f}x smaller)")
    orig_path.unlink()
    pal_path.unlink()

    # 4. Figure: original vs quantized versions
    show = [4, 8, 16, 32]
    fig, axes = plt.subplots(1, len(show) + 1, figsize=(18, 3.6))
    axes[0].imshow(img)
    axes[0].set_title(f"Original ({n_unique:,} colors)", fontsize=12)
    for ax, k in zip(axes[1:], show):
        c, l, _ = results[k]
        ax.imshow(c[l].reshape(h, w, 3))
        ax.set_title(f"K = {k} colors", fontsize=12)
    for ax in axes:
        ax.axis("off")
    fig.suptitle("Same photo, fewer colors: K-means color quantization", fontsize=14)
    fig.tight_layout()
    fig.savefig(OUT / "01_comparison.png", dpi=130)
    plt.close(fig)

    # 5. Figure: the 16-color palette K-means found, sorted by how much of the image it covers
    centers, labels, _ = results[16]
    share = np.bincount(labels, minlength=16) / len(labels)
    order = np.argsort(share)[::-1]
    fig, ax = plt.subplots(figsize=(10, 2.6))
    left = 0
    for i in order:
        ax.barh(0, share[i], left=left, color=centers[i], edgecolor="white")
        if share[i] > 0.04:
            ax.text(left + share[i] / 2, 0, f"{share[i]:.0%}", ha="center", va="center",
                    fontsize=9, color="white" if centers[i].mean() < 0.5 else "black")
        left += share[i]
    ax.set_xlim(0, 1)
    ax.axis("off")
    ax.set_title("The 16 colors K-means picked (width = share of pixels)", fontsize=13)
    fig.tight_layout()
    fig.savefig(OUT / "02_palette.png", dpi=150)
    plt.close(fig)

    # 6. Figure: error vs K (the "elbow" - diminishing returns)
    ks = list(results)
    errs = [results[k][2] for k in ks]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.plot(ks, errs, "o-", color="#2b6cb0", lw=2)
    for k, e in zip(ks, errs):
        ax.annotate(f"{e:.0f}", (k, e), textcoords="offset points", xytext=(6, 6), fontsize=9)
    ax.set_xscale("log", base=2)
    ax.set_xticks(ks)
    ax.set_xticklabels(ks)
    ax.set_xlabel("K (number of colors)")
    ax.set_ylabel("Avg squared error per pixel")
    ax.set_title("More colors = less error, but with diminishing returns", fontsize=12)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT / "03_error_vs_k.png", dpi=150)
    plt.close(fig)

    # 7. Figure: the pixels in 3D color space, colored by the cluster they ended up in
    centers, labels, _ = results[8]
    idx = rng.choice(len(pixels), 4000, replace=False)
    fig = plt.figure(figsize=(11, 5))
    for j, (title, colors) in enumerate([
        ("Pixels in RGB space (true colors)", pixels[idx]),
        ("Same pixels after K-means (K = 8)", centers[labels[idx]]),
    ]):
        ax = fig.add_subplot(1, 2, j + 1, projection="3d")
        ax.scatter(*pixels[idx].T, c=colors, s=4)
        if j == 1:
            ax.scatter(*centers.T, c="black", s=120, marker="X", label="cluster centers")
            ax.legend(loc="upper left", fontsize=9)
        ax.set_xlabel("R"); ax.set_ylabel("G"); ax.set_zlabel("B")
        ax.set_title(title, fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT / "04_rgb_clusters.png", dpi=150)
    plt.close(fig)

    print(f"\nSaved figures to {OUT}/")


if __name__ == "__main__":
    main()
