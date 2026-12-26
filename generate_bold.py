"""Build the normal-width bold face from the cleaned Regular outlines."""

import fontforge

font = fontforge.open("build/regular-source.sfd")
font.fontname = "3270-Bold"
font.fullname = "IBM 3270 Bold"
font.weight = "Bold"
font.os2_weight = 700
font.os2_stylemap = 32
font.macstyle = 1
font.os2_panose = (2, 0, 8, 9, 0, 0, 0, 0, 0, 0)


def embolden(glyph):
    code = glyph.unicode
    # Preserve edge-to-edge terminal tiles, block fills and braille dots.
    if 0x2500 <= code <= 0x259F or 0x2800 <= code <= 0x28FF:
        return
    if 0x1FB00 <= code <= 0x1FBFF or not glyph.isWorthOutputting():
        return
    original = glyph.foreground
    if not original:
        return
    left, bottom, right, top = glyph.boundingBox()
    # Keep small counters open and avoid pushing ink into adjacent cells.
    margin = min(left, 1080 - right)
    amount = min(68, max(44, int((top - bottom) * 0.09)), int(2 * margin))
    while amount >= 12:
        glyph.correctDirection()
        glyph.stroke("circular", amount, "butt", "miter", ("removeinternal",))
        glyph.simplify(0.5)
        glyph.round()
        # Rounding quadratic curves for TrueType can close tiny gaps.
        quadratic = glyph.foreground
        quadratic.is_quadratic = True
        quadratic.round()
        if (
            len(quadratic) == len(original)
            and not glyph.selfIntersects()
            and not quadratic.selfIntersects()
        ):
            return
        glyph.foreground = original
        amount //= 2


for glyph in font.glyphs():
    embolden(glyph)
    glyph.width = 1080

for extension in ("ttf", "otf", "woff", "svg", "pfm"):
    font.generate("build/3270-Bold." + extension)
