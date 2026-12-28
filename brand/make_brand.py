"""Draws the GoView icon and logo. Run: python3 make_brand.py"""
import io, pathlib, cairocffi as c
from PIL import Image
D = pathlib.Path(__file__).resolve().parent
RED, DARK = (0.84, 0.09, 0.13), (0.13, 0.13, 0.15)

def rr(x, X, Y, w, h, r):
    p = 3.14159265
    x.new_sub_path(); x.arc(X+w-r, Y+r, r, -p/2, 0); x.arc(X+w-r, Y+h-r, r, 0, p/2)
    x.arc(X+r, Y+h-r, r, p/2, p); x.arc(X+r, Y+r, r, p, 1.5*p); x.close_path()

def mark(x, s):
    x.save(); x.scale(s/100, s/100)
    x.set_source_rgb(*RED); rr(x, 2, 2, 96, 96, 22); x.fill()
    x.set_source_rgb(1, 1, 1); rr(x, 17, 22, 66, 46, 7); x.fill()
    rr(x, 44, 66, 12, 10, 1); x.fill(); rr(x, 33, 75, 34, 6, 3); x.fill()
    x.set_source_rgb(*RED); x.move_to(41, 30)
    for a, b in [(41, 58), (47.5, 52), (52, 61.5), (57, 59), (52.6, 50), (61, 49)]: x.line_to(a, b)
    x.close_path(); x.fill(); x.restore()

def png(w, h, f):
    s = c.ImageSurface(c.FORMAT_ARGB32, w, h); f(c.Context(s)); b = io.BytesIO(); s.write_to_png(b)
    return Image.open(b).convert("RGBA")

icon = lambda n: png(n, n, lambda x: mark(x, n))
icon(1024).save(D/"icon.png")
S = [16, 20, 24, 32, 40, 48, 64, 128, 256]
ims = [icon(n) for n in S]
ims[-1].save(D/"icon.ico", sizes=[(n, n) for n in S], append_images=ims[:-1])
icon(32).save(D/"tray-icon.ico", sizes=[(32, 32)], bitmap_format="bmp")  # the app reads BMP icons only here

def logo(fg):
    def f(x):
        x.translate(12, 12); mark(x, 216); x.translate(-12, -12)
        x.select_font_face("DejaVu Sans", 0, 1); x.set_font_size(118)
        x.set_source_rgb(*RED); x.move_to(262, 128); x.show_text("GoView")
        x.select_font_face("DejaVu Sans", 0, 0); x.set_font_size(35)
        x.set_source_rgb(*fg); x.move_to(268, 192); x.show_text("PCLE Remote Support")
    return png(780, 240, f)
logo(DARK).save(D/"logo_light.png"); logo((1, 1, 1)).save(D/"logo_dark.png")
