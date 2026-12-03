# The World Today — Thursday 3 December 2026

A one-image newspaper front page summing up the world news of
Thursday 3 December 2026, drawn entirely in pure-stdlib Python.

## The day's stories

1. **Kim in Beijing** — Kim Jong Un, on his first state visit to China,
   holds talks with Xi Jinping in Beijing; the two leaders vow closer
   ties and agree to defend their sovereignty and security together.
2. **Senate votes to let Epstein victims sue** — the US Senate passes a
   bill letting states and victims sue for the Epstein files, and sends
   it to President Trump.
3. **Trump authorises US military aid to Syria** — a sharp turn in
   Washington's policy towards Damascus.
4. **Storms flood Southern California** — extreme rainfall slams the
   coast with floods and mudslides as a powerful winter storm arrives.

## How it is made

`draw.py` renders the 1024x1024 front page with a scanline rasterizer,
a hand-written 5x7 bitmap font, and a PNG encoder built on `zlib` and
`struct` — standard library only, no network, no system fonts, no
timestamps, so every run produces the same bytes. `main.py` copies the
resulting `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`.

## Run it

```sh
python3 draw.py            # regenerate entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see `LICENSE`.
