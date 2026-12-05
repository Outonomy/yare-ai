# Drawing style: every drawing in a deck

Read this, then the product's look you were given (the project file's *Look*, or the screenshots named in your
brief). Where neither exists, take the colours from two or three real screenshots, and say which you used.

## The file

- One file `<deck>/mock/<id>.html` holding a single `<svg>` and nothing else: no `<html>`, `<style>`, `<script>`,
  external fonts or images. It goes onto the page and into a video frame rendered headless.
- `viewBox="0 0 1150 H"`, H at most 760, `width="100%" style="display:block"`. Literal colours and inline
  attributes only, no CSS variables.
- Build it with `svg.py` (text, boxes, arrows, callouts) from a short script in the scratch folder your brief names.

## The look

- The system UI font for words; a monospace font for numbers, sizes and code (`svg.py`'s `SANS` and `MONO`).
  Text at least 15 px in the viewBox, so it still reads at 60%.
- **Mocks** sketch the real product in its own colours, cropped to the part the point is about, with a little
  context to say where it is. Simple and legible beats detailed; placeholders (pictures, icons) can be soft
  coloured rectangles.
- **Diagrams and charts** sit on a light ground (`#f3f3f1`) with dark ink (`#1f1f1f`), and colour only for
  meaning: green `#1e8f5f` ok or after, red `#c0302d` a problem or before, amber `#b36b00` a fallback, blue
  `#2f6fbf` what is proposed. One idea per drawing; every box, arrow and colour means something.
- **Today and after** side by side, labelled "Today" and "After", when the item changes something.
- **Callouts** (`callout()`): a small yellow label with a line to the new thing, a few words.
- The product's words in a drawing are its real words, or the proposed ones in quotes. The example data is the
  data your brief gives, on every drawing.

## Check before you finish

`python3 <skill folder>/mocks.py <deck> <id>`, then look at `<deck>/pictures/<id>.png`. Fix anything clipped,
overlapping or unreadable, and anything that doesn't show what the brief asked.
