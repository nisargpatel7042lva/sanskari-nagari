import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from photomodel import Model
A = sys.argv[sys.argv.index('--') + 1:]; T, OUT = A[0], A[1]
m = Model('palace'); m.photo(f'{T}/tex/palace.png', f'{T}/palace.json', 0.149, 630, 663, f'{T}/tex/palace_n.png'); R = m.colour('roof', (150, 128, 98))
B = 662; s = m.slab; L = m.lathe
# the long body behind everything, and the wing at the back
s(56, 1200, B, 0, 58, clip=572, flat=True, roof=R); s(570, 1025, B, -58, 146, clip=560, flat=True, roof=R)
# north wing
s(50, 160, B, 6, 20, clip=566, roof=R); s(66, 98, B, 8.5, 6, clip=578, roof=R); L(84, 515, 579, 14, 4.6); L(60, 586, 612, 6, 6.4)
s(112, 158, B, 2, 14, clip=556, roof=R); L(136, 458, 557, 25, -6, 24); s(155, 222, B, 13, 22, clip=533, flat=True, roof=R); s(160, 245, B, 4, 22, clip=520, flat=True, roof=R); L(208, 432, 522, 38, -8, 28)
for x in (171, 238): L(x, 485, 522, 8, 2.5, 12)
s(218, 282, B, 7.5, 20, clip=566, roof=R); s(238, 282, B, 3, 20, clip=550, roof=R); s(278, 320, B, 5, 16, clip=533, flat=True, roof=R); L(298, 458, 534, 25, -4, 24); s(278, 334, B, 10, 16, clip=533, roof=R); L(302, 518, 536, 13, 5, 14); s(330, 352, B, 7, 16, clip=528, roof=R); L(349, 491, 530, 14, 1, 16)
# the great tower
s(344, 482, B, 5.5, 30, clip=523, roof=R); s(345, 479, B, 9, 0, clip=579, flat=True, roof=R); m.shaft(417, 336, 526, 36, -9); 
for x, d in ((394, -4.6), (446, -4.6)): L(x, 296, 345, 9, d, 10, at=395 if x < 417 else 439); L(x, 296, 345, 9, -13.6, 10, at=395 if x < 417 else 439)
m.shaft(427, 330, 340, 16, -9, at=417, solid=False); L(427, 248, 332, 17, -9, 16, at=417)
# middle: the Durbar front with its big dome
s(480, 563, B, 10, 30, clip=464, roof=R); s(667, 758, B, 10, 30, clip=462, roof=R); s(500, 545, B, 11.5, 0, clip=572, roof=R); s(695, 742, B, 11.5, 0, clip=572, roof=R)
s(561, 669, B, 18, 30, clip=459, flat=True, roof=R); s(577, 653, B, 18.8, 20, clip=440, roof=R); s(572, 660, B, 22, 0, clip=619, flat=True, roof=R)
for x in (573, 658): L(x, 440, 461, 9, 15.5, 12)
for x in (486, 556, 675, 745): L(x, 455, 500, 9, 7.5, 12)
L(616, 319, 470, 51, 1, 32)
# south wing
s(754, 884, B, 5, 30, clip=533, flat=True, roof=R); s(752, 883, B, 9, 0, clip=564, flat=True, roof=R); L(794, 498, 534, 20, -8, 20)
s(866, 1202, B, 6, 34, clip=536, flat=True, roof=R); s(903, 977, B, 9, 26, clip=488, roof=R); s(1080, 1152, B, 9, 26, clip=488, roof=R); s(964, 1086, B, 12.5, 26, clip=537, flat=True, roof=R); s(985, 1064, B, 13.2, 26, clip=458, roof=R); s(1150, 1202, B, 7.6, 20, clip=536, roof=R)
for x, a, b, r in ((880, 492, 545, 15), (978, 455, 545, 16), (1071, 455, 545, 16), (1175, 480, 545, 17)): L(x, a, b, r, 8 if x in (978, 1071) else 3.4, 16)
for x in (898, 1152): L(x, 477, 540, 10, 3, 8)
for x, w in ((948, 16), (1118, 17), (1175, 11)): s(x - w, x + w, B, 11.6, 0, clip=585, flat=True, roof=R)
s(1040, 1086, B, 20, 0, clip=617, roof=R)
m.finish(OUT)
