# Product videos

Put product clips here as short, muted, looping MP4 + WebM files (not GIFs: GIF
is limited to 256 colours and is typically 5–10× larger than the same clip as video).

Suggested names: `adt.mp4` / `adt.webm` / `adt-poster.jpg` (and the same for `sel`, `onc`).

To show a video instead of the drawn placeholder, replace `{{pv_adt}}` (etc.)
in the page under `_src/pages/` with:

```html
<div class="pv">
  <video class="pv-video" autoplay muted loop playsinline preload="metadata"
         poster="/assets/video/adt-poster.jpg">
    <source src="/assets/video/adt.webm" type="video/webm">
    <source src="/assets/video/adt.mp4" type="video/mp4">
  </video>
</div>
```

then run `python _src/build.py`.
