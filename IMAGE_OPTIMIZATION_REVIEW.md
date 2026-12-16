# Image optimization review

This branch adds a **non-destructive** image optimization helper for BV Mug Prints.

## Why this is staged separately

The current site has a large image library. Replacing image URLs before checking every product card, gallery, hero banner, and JavaScript-generated path could break listings. This first step creates WebP copies and a report while keeping every original file intact. It does not change `index.html`, product image paths, or the live `main` branch.

## Run locally

1. Download/clone this branch, or download the repository ZIP.
2. Install Python 3.10+ and Pillow:

   ```bash
   python -m pip install Pillow
   ```

3. From the repository root, run:

   ```bash
   python tools/optimize_images.py
   ```

Optional quality adjustment:

```bash
python tools/optimize_images.py --quality 84
```

The script:
- scans PNG/JPG/JPEG files;
- skips tiny files and animated images;
- creates a same-name `.webp` copy beside each eligible original;
- preserves transparency and available ICC/EXIF metadata;
- writes `webp-optimization-report.csv`;
- never deletes or overwrites original assets.

## Before enabling WebP on the website

- Review the CSV and compare each WebP with its original, especially text-heavy designs, transparent artwork, and product mockups.
- Do not use a WebP if it is larger or visibly lower quality.
- Check all image references in `index.html` and scripts before switching paths.
- Test product category filters, search, product detail views, banners, mobile layout, and direct image URLs on a preview branch.
- Keep original PNG/JPEG files until the updated site has been verified.

## Separate cleanup item

The repository audit also flagged several 2-byte files named like `Combogiftset-*.png`. They should be inspected individually before deletion or replacement; this helper intentionally does not touch them.
