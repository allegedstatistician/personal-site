# Ink paintings

Every post can carry one ink-wash painting. It sits behind the page, fixed to the
window, and fades as the reader scrolls. These scripts draw the paintings in code;
any grayscale ink image on a pure white background works too, including a scan of
real brushwork.

The full art direction (subjects, mood, a prompt template, a checklist) is in the
**Art guide** tab of the *Personal site spec* doc.

## Setup

```sh
python3 -m pip install numpy opencv-python pillow
```

## Make a piece for a post

```sh
cd art
mkdir -p out
python3 landscape.py 9 out/walking-into-fog.png large   # seed, output, slot
python3 export.py out/walking-into-fog.png ../src/assets/ink/walking-into-fog.webp
```

Then point the post at it in its front matter:

```yaml
ink:
  image: ../../assets/ink/walking-into-fog.webp
  position: 100% 30%   # optional: which part of the painting fills the window
```

Change the seed for a different painting from the same recipe. A post with no `ink`
uses `src/assets/ink/mountain.webp`.

## The rules every piece follows

- Grayscale ink on pure white. No colour, seal, text or frame. The page blends the
  white away, so the painting sits on the paper colour without a box.
- Post pieces are 2400 × 1780. Keep the heaviest ink in the right 40%; the left half
  sits under the text, where the clearing mutes it, so keep it to light ridges and mist.
- The landing piece (`engine.py`) is 2400 × 1500.
- It should still read at 20% strength, which is where the fade ends.

## Scripts

| File | What it draws |
| --- | --- |
| `ink.py` | The toolkit: brush strokes with bristles and dry-brush breakup, washes with pooled edges, mist, layers. |
| `landscape.py` | Mountains and mist. `large` is the post slot; `tall` and `wide` are older shapes. |
| `engine.py` | The landing: Babbage's Analytical Engine. `--layers` splits out the big circle; `--name` leaves a name as bare paper in the central wheel. |
| `export.py` | PNG to the WebP the site uses. |
