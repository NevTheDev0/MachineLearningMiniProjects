# #LARP: Compressing a Photo with K-means

**LARP = Learning AI through Real Projects.**

This project shrinks a photo from **96,615 colors to just a few** using K-means clustering, then looks at what the algorithm decided to keep and what it threw away.

![Comparison](screenshots/01_comparison.png)

## The idea

Every pixel is a point in 3D color space: (R, G, B). K-means groups those 273,280 points into K clusters. Replace each pixel with its cluster's center, and the photo now uses only K colors.

Nothing is labeled and there is no "right answer", which makes this **unsupervised learning**.

![RGB clusters](screenshots/04_rgb_clusters.png)

## Results

| K (colors) | Avg squared error / pixel | Bits per pixel |
|---|---|---|
| 2 | 1285.2 | 1 (vs 24) |
| 4 | 456.4 | 2 |
| 8 | 211.1 | 3 |
| 16 | 116.7 | 4 |
| 32 | 64.8 | 5 |
| 64 | 38.6 | 6 |

- Going from 2 → 8 colors cuts the error by **~84%**. Going from 16 → 64 only removes another ~78 points. That's the classic diminishing-returns "elbow".
- Saving the 16-color version as a palette PNG: **470 KB → 59 KB (7.9× smaller)**.

## What I found

K-means doesn't care which colors are *important*. It only cares which colors cover the most pixels.

![Palette](screenshots/02_palette.png)

- With 16 colors, **3 slots go to the sky** (~35% of the pixels), all very similar pale blues.
- The temple's **red and orange**, the most eye-catching part of the photo, get the **two smallest slots** (~2% each).
- At K = 4 the red disappears completely and the temple turns brown-grey.

This happens because K-means minimizes *total* squared error, so big areas win. A human would make different choices.

## Run it

```bash
pip install -r requirements.txt
python quantize.py                  # uses scikit-learn's built-in sample photo
python quantize.py my_photo.jpg     # or your own image
```

The figures are saved to `screenshots/`.

## Files

```
quantize.py                       # the whole project
requirements.txt
screenshots/
  00_terminal_output.png          # error + file size results
  01_comparison.png               # original vs 4 / 8 / 16 / 32 colors
  02_palette.png                  # the 16 colors K-means chose
  03_error_vs_k.png               # elbow plot
  04_rgb_clusters.png             # pixels in 3D color space
```

## Next

- Cluster in a perceptual color space (CIELAB) instead of RGB, so that the distances match what our eyes notice.
- Weight pixels by importance, so that small vivid regions aren't drowned out by the sky.
