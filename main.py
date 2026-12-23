import os
import math
import struct
import zlib

W = H = 1024
S = 2
SW, SH = W * S, H * S
INK = '#382820'
CREAM = '#f8ecd3'
ORANGE = '#ed993d'
LIGHT = '#ffc46a'
STRIPE = '#c66a2a'
COFFEE = '#623b28'


def rgb(c):
    return bytes.fromhex(c.lstrip('#'))


canvas = bytearray(rgb(CREAM) * (SW * SH))


def span(y, x0, x1, color):
    if 0 <= y < SH:
        a, b = max(0, int(math.ceil(x0))), min(SW, int(math.ceil(x1)))
        if b > a:
            pos = (y * SW + a) * 3
            canvas[pos:pos + (b - a) * 3] = color * (b - a)


def poly(points, color):
    pts = [(x * S, y * S) for x, y in points]
    color = rgb(color)
    ymin = max(0, int(min(y for x, y in pts)))
    ymax = min(SH, int(math.ceil(max(y for x, y in pts))))
    edges = list(zip(pts, pts[1:] + pts[:1]))
    for y in range(ymin, ymax):
        yy = y + 0.5
        xs = []
        for (x1, y1), (x2, y2) in edges:
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], color)


def disk(x, y, rx, ry, color):
    x, y, rx, ry = x * S, y * S, rx * S, ry * S
    c = rgb(color)
    for py in range(max(0, int(y - ry)), min(SH, int(math.ceil(y + ry)))):
        t = (py + 0.5 - y) / ry
        if abs(t) < 1:
            dx = rx * math.sqrt(1 - t * t)
            span(py, x - dx, x + dx, c)


def line(points, color=INK, width=7):
    r = width / 2
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy)
        if length:
            nx, ny = -dy * r / length, dx * r / length
            poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                  (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], color)
    for x, y in points:
        disk(x, y, r, r, color)


def shape(points, fill, width=7, outline=INK):
    if width:
        line(points + points[:1], outline, width)
    poly(points, fill)


def ellipse(x, y, rx, ry, fill, width=7, angle=0):
    a = math.radians(angle)
    pts = []
    for i in range(80):
        t = i * math.tau / 80
        u, v = rx * math.cos(t), ry * math.sin(t)
        pts.append((x + u * math.cos(a) - v * math.sin(a),
                    y + u * math.sin(a) + v * math.cos(a)))
    shape(pts, fill, width)


def path(start, commands):
    pts = [start]
    for cmd in commands:
        p = pts[-1]
        if len(cmd) == 2:
            pts.append(cmd)
        else:
            x1, y1, x2, y2, x3, y3 = cmd
            for i in range(1, 19):
                t = i / 18
                u = 1 - t
                pts.append((u**3 * p[0] + 3*u*u*t*x1 + 3*u*t*t*x2 + t**3*x3,
                            u**3 * p[1] + 3*u*u*t*y1 + 3*u*t*t*y2 + t**3*y3))
    return pts


def blob(start, commands, color, width=7):
    shape(path(start, commands), color, width)


# Quiet warm room: the floor provides a clear stage for the evidence.
poly([(0, 574), (1024, 574), (1024, 1024), (0, 1024)], '#dca86c')
poly([(0, 564), (1024, 564), (1024, 596), (0, 596)], '#e9c38d')
line([(0, 564), (1024, 564)], width=6)
line([(0, 596), (1024, 596)], '#9e7147', 4)
for points in [[(0, 733), (1024, 733)], [(0, 927), (1024, 927)],
               [(209, 596), (90, 733)], [(566, 596), (545, 733)],
               [(952, 596), (1024, 700)], [(358, 733), (300, 927)],
               [(884, 733), (970, 927)], [(139, 927), (90, 1024)],
               [(644, 927), (655, 1024)]]:
    line(points, '#bb8855', 3)
# Ground shadows.
ellipse(783, 823, 185, 30, '#bc8754', 0)
ellipse(196, 789, 158, 29, '#bc8754', 0)

# A curling tail, behind the perfectly upright sitter.
blob((828, 756), [(907, 786, 976, 759, 966, 683),
    (963, 657, 938, 650, 923, 668), (912, 681, 929, 709, 914, 725),
    (899, 742, 872, 719, 847, 720)], ORANGE, 9)
blob((940, 655), [(962, 651, 974, 676, 968, 699), (953, 705, 940, 700, 923, 691),
    (919, 676, 925, 661, 940, 655)], STRIPE, 0)

# Body and haunches.
blob((691, 473), [(645, 514, 650, 585, 633, 657),
    (612, 728, 621, 796, 664, 813), (710, 830, 815, 834, 863, 807),
    (894, 787, 880, 710, 861, 651), (844, 594, 850, 514, 811, 480)], ORANGE, 9)
ellipse(672, 741, 44, 68, LIGHT, 7, -10)
blob((719, 512), [(690, 568, 700, 683, 716, 749),
    (738, 785, 804, 775, 819, 735), (839, 644, 814, 560, 788, 515)], '#ffe0a0', 0)
for pts in [[(651, 578), (680, 591), (647, 610)],
            [(643, 632), (675, 649), (636, 665)],
            [(854, 574), (828, 593), (864, 607)],
            [(866, 635), (839, 653), (876, 670)]]:
    shape(pts, STRIPE, 0)

# The raised oath arm is a distinctly separate, clean paw.
blob((830, 595), [(854, 579, 872, 554, 882, 526),
    (878, 508, 872, 484, 878, 473), (885, 462, 895, 470, 901, 484),
    (898, 454, 899, 438, 911, 437), (923, 436, 923, 458, 926, 480),
    (933, 456, 942, 452, 950, 461), (958, 472, 949, 492, 947, 508),
    (970, 488, 982, 499, 970, 518), (962, 532, 946, 542, 932, 548),
    (919, 598, 895, 640, 863, 660)], LIGHT, 8)
line([(902, 485), (904, 502)], width=4)
line([(926, 480), (926, 500)], width=4)
line([(946, 508), (939, 519)], width=4)

# Big head, high pointed ears, and orange tabby markings.
blob((622, 347), [(609, 312, 613, 252, 625, 207),
    (630, 193, 677, 224, 697, 245), (731, 232, 777, 234, 802, 247),
    (825, 224, 863, 195, 873, 203), (887, 245, 889, 307, 880, 343),
    (913, 389, 887, 451, 850, 478), (794, 520, 703, 522, 651, 481),
    (613, 451, 591, 394, 622, 347)], LIGHT, 9)
shape([(632, 222), (641, 300), (682, 258)], '#dc8870', 5)
shape([(860, 220), (817, 260), (869, 300)], '#dc8870', 5)
blob((713, 244), [(721, 245, 730, 242, 737, 242), (739, 267, 733, 285, 725, 305),
    (721, 284, 715, 263, 713, 244)], STRIPE, 0)
blob((751, 241), [(760, 240, 771, 244, 779, 246), (777, 275, 768, 287, 760, 301),
    (758, 277, 753, 258, 751, 241)], STRIPE, 0)
shape([(611, 366), (647, 378), (614, 392)], STRIPE, 0)
shape([(618, 414), (649, 417), (632, 439)], STRIPE, 0)
shape([(886, 361), (855, 377), (889, 386)], STRIPE, 0)
shape([(881, 411), (850, 420), (867, 439)], STRIPE, 0)

# Wide, white eyes; both pupils deliberately look up and away from the mug.
ellipse(693, 358, 43, 56, '#fffaf0', 7, -8)
ellipse(801, 353, 43, 56, '#fffaf0', 7, 8)
ellipse(709, 335, 14, 24, INK, 0)
ellipse(817, 330, 14, 24, INK, 0)
disk(714, 327, 5, 7, '#ffffff')
disk(822, 322, 5, 7, '#ffffff')
line(path((653, 291), [(671, 278, 691, 276, 707, 284)]), width=7)
line(path((781, 279), [(801, 268, 824, 272, 837, 283)]), width=7)
# Pale muzzle and a very small, tightly shut mouth.
ellipse(718, 438, 39, 27, '#ffe9bc', 0)
ellipse(774, 438, 39, 27, '#ffe9bc', 0)
blob((733, 411), [(743, 407, 755, 407, 766, 412), (762, 426, 753, 430, 748, 432),
    (742, 429, 736, 422, 733, 411)], '#9f5845', 5)
line([(748, 432), (748, 448)], width=4)
line(path((730, 451), [(739, 447, 756, 446, 765, 450)]), width=4)
for pts in [[(681, 433), (637, 424)], [(680, 447), (631, 451)],
            [(807, 432), (853, 419)], [(810, 445), (861, 447)]]:
    line(pts, width=3)

# Incriminating tucked front paw, partially covered by the immaculate one.
blob((716, 612), [(704, 651, 703, 724, 696, 759),
    (682, 765, 677, 788, 693, 800), (706, 810, 742, 809, 753, 799),
    (764, 786, 746, 770, 745, 752), (748, 701, 756, 650, 750, 617)], ORANGE, 7)
blob((702, 728), [(710, 738, 716, 720, 725, 729), (734, 738, 741, 724, 748, 732),
    (746, 754, 746, 770, 753, 781), (764, 793, 752, 804, 736, 806),
    (720, 811, 703, 809, 693, 800), (677, 788, 682, 765, 696, 759),
    (699, 750, 699, 736, 702, 728)], COFFEE, 6)
line([(701, 785), (701, 796)], '#b48357', 3)
line([(718, 787), (718, 801)], '#b48357', 3)
blob((771, 613), [(762, 656, 761, 728, 759, 772),
    (748, 785, 749, 807, 766, 814), (783, 820, 818, 816, 826, 805),
    (833, 790, 814, 780, 811, 767), (812, 710, 813, 658, 803, 619)], LIGHT, 8)
line([(774, 795), (774, 810)], width=3)
line([(792, 796), (793, 812)], width=3)

# Coffee spill: broad, organic, and visually attached to the open mug.
blob((247, 726), [(270, 691, 337, 707, 353, 732),
    (392, 719, 431, 738, 413, 756), (461, 762, 454, 789, 419, 792),
    (447, 823, 399, 847, 359, 831), (339, 857, 283, 845, 283, 826),
    (239, 841, 195, 823, 218, 802), (177, 787, 202, 750, 247, 726)], COFFEE, 6)
line(path((288, 815), [(314, 828, 333, 825, 347, 818)]), '#95613c', 5)
ellipse(428, 840, 10, 6, COFFEE, 0)
ellipse(453, 806, 7, 5, COFFEE, 0)

# Mug handle behind the body; the dark ellipse of the mouth faces the viewer.
ellipse(128, 639, 64, 56, '#fffdf6', 8, -24)
ellipse(128, 639, 37, 29, '#dca86c', 6, -24)
blob((79, 664), [(66, 683, 78, 746, 100, 766), (142, 793, 233, 789, 287, 756),
    (320, 728, 320, 666, 289, 638), (237, 619, 125, 635, 79, 664)], '#fffdf6', 9)
blob((93, 723), [(140, 751, 203, 744, 246, 723), (259, 734, 272, 747, 287, 756),
    (233, 789, 142, 793, 100, 766)], '#dedbd0', 0)
ellipse(282, 697, 55, 70, '#fffdf6', 8, 15)
ellipse(282, 697, 40, 54, '#826550', 5, 15)
ellipse(284, 710, 35, 39, '#382820', 0, 15)
blob((291, 735), [(305, 733, 316, 742, 331, 749), (341, 759, 327, 776, 314, 771),
    (303, 764, 297, 752, 291, 735)], COFFEE, 0)

# A readable alternating trail, each print made of one pad and four toes.
def paw(x, y, angle, scale=1):
    a = math.radians(angle)
    def local(u, v):
        return (x + scale * (u * math.cos(a) - v * math.sin(a)),
                y + scale * (u * math.sin(a) + v * math.cos(a)))
    px, py = local(0, 5)
    ellipse(px, py, 15 * scale, 12 * scale, COFFEE, 0, angle)
    for u, v, r in [(-17, -10, 6), (-7, -19, 7), (7, -19, 7), (18, -10, 6)]:
        px, py = local(u, v)
        ellipse(px, py, r * scale, (r + 2) * scale, COFFEE, 0, angle)


for x, y, a, s in [(437, 864, 68, 1.18), (481, 798, 71, 1.18),
                    (535, 866, 72, 1.18), (576, 800, 65, 1.18),
                    (631, 862, 58, 1.18), (680, 836, 38, 1.10)]:
    paw(x, y, a, s)

# Box filter from 2048 square to 1024 square, then encode PNG by hand.
assert W == H == 1024
raw = bytearray()
for y in range(H):
    raw.append(0)
    row0 = (y * 2) * SW * 3
    row1 = row0 + SW * 3
    for x in range(W):
        p = row0 + x * 6
        q = row1 + x * 6
        for c in range(3):
            raw.append((canvas[p+c] + canvas[p+3+c] + canvas[q+c] + canvas[q+3+c] + 2) // 4)


def chunk(kind, data):
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)


png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
       + chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b''))
assert len(png) <= 1_048_576
outdir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
os.makedirs(outdir, exist_ok=True)
with open(os.path.join(outdir, 'entry.png'), 'wb') as f:
    f.write(png)
