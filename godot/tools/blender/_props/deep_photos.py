"""Black and white photographs of one group of people and the places they worked in, each different: flat shapes of card in a frame, so
that a painter sees a picture and not a hole. No faces, no writing. Drawn in a wall frame: the room toward -y, (u, z) the middle.
"""
import math
import random

from .deep_works import shade

INK, PAPER = (.13, .12, .11, 1.), (.82, .78, .70, 1.)


def G(v, warm=.06): return (min(1., v * (1 + warm)), v, v * (1 - warm * 1.6), 1.)


class Card:
    """a picture plane w by h: shapes laid one on another, each a hair prouder"""

    def __init__(self, s, u, z, w, h, y, sky): self.s, self.u, self.z, self.w, self.h, self.y, self.k = s, u, z, w, h, y, 0; self.poly([(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)], sky)

    def poly(self, P, v):
        self.k += 1; t = .0016
        P = [(min(.5, max(-.5, a)), min(.5, max(-.5, b))) for a, b in P]
        self.s.prism([(a * self.w, b * self.h) for a, b in P], t, G(v), 'y', (self.u, self.y - .0012 * self.k, self.z))

    def disc(self, a, b, r, v, k=1., n=14): self.poly([(a + r * math.cos(6.2832 * i / n) * min(1, self.h / self.w), b + r * k * math.sin(6.2832 * i / n) * min(1, self.w / self.h)) for i in range(n)], v)

    def ridge(self, z, amp, v, g, n=11, base=-.5): P = [(-.5 + i / (n - 1), z + amp * g.uniform(-1, 1)) for i in range(n)]; self.poly([(-.5, base)] + [(.5, base)] + P[::-1], v)

    def person(self, a, foot, h, v, skin=.62, dress=False, hair=.16, arm=0., hat=False):
        """someone standing: legs or a skirt, a body, an arm, a head"""
        q = h * self.h / self.w                             # a height as a width
        w = .13 * q
        if dress: self.poly([(a - w * 1.1, foot + h * .12), (a + w * 1.1, foot + h * .12), (a + w * .55, foot + h * .60), (a - w * .55, foot + h * .60)], v)
        else:
            for k in (-1, 1): self.poly([(a + k * w * .55 - w * .34, foot), (a + k * w * .55 + w * .34, foot), (a + k * w * .3 + w * .4, foot + h * .5), (a + k * w * .3 - w * .4, foot + h * .5)], v * .8)
        self.poly([(a - w * .6, foot + h * .46), (a + w * .6, foot + h * .46), (a + w * .95, foot + h * .80), (a + w * .5, foot + h * .85), (a - w * .5, foot + h * .85), (a - w * .95, foot + h * .80)], v)
        for k in (-1, 1): e = arm if k > 0 else 0; self.poly([(a + k * w * .72, foot + h * .80), (a + k * w * 1.02, foot + h * .78), (a + k * w * (1.35 + 2.2 * e), foot + h * (.46 + .36 * e)), (a + k * w * (1.1 + 2.2 * e), foot + h * (.44 + .36 * e))], v * .9)
        self.disc(a, foot + h * .925, .066 * h, skin, 1.15); self.poly([(a - w * .52, foot + h * .91), (a - w * .46, foot + h * .985), (a, foot + h * 1.01), (a + w * .46, foot + h * .985), (a + w * .52, foot + h * .91), (a + w * .3, foot + h * .955), (a - w * .3, foot + h * .955)], hair)
        if hat: self.poly([(a - w, foot + h * .955), (a + w, foot + h * .955), (a + w * .4, foot + h * .975), (a + w * .36, foot + h * 1.05), (a - w * .36, foot + h * 1.05), (a - w * .4, foot + h * .975)], .7)


def picture(s, u, z, w, h, y, kind, seed):
    """kind 0..29"""
    g = random.Random(seed * 31 + kind); C = lambda v: Card(s, u, z, w, h, y, v); sg = g.choice((-1, 1))
    if kind == 0:                                           # she, from the waist up
        c = C(.55); c.ridge(-.05, .06, .42, g); c.poly([(-.34, -.5), (.34, -.5), (.25, -.12), (.10, -.02), (-.10, -.02), (-.25, -.12)], .22); c.poly([(-.06, -.05), (.06, -.05), (.05, .08), (-.05, .08)], .60); c.disc(0, .18, .15, .68, 1.25); c.poly([(-.19, -.02), (-.20, .22), (-.12, .36), (.04, .39), (.17, .30), (.20, .04), (.14, .02), (.13, .22), (.02, .30), (-.11, .22), (-.13, -.02)], .13)
    elif kind == 1:                                         # at the easel, out of doors
        c = C(.74); c.ridge(.02, .05, .52, g); c.ridge(-.18, .02, .62, g)
        for a in (.02, .30): c.poly([(a - .01, -.42), (a + .012, -.42), (.17, .34), (.15, .34)], .16)
        c.poly([(.0, -.10), (.34, -.10), (.34, .26), (.0, .26)], .84); c.poly([(.03, -.07), (.31, -.07), (.31, .04), (.03, .10)], .44); c.person(-.22, -.42, .72, .20, arm=.6, dress=True)
    elif kind == 2:                                         # five of them before a wall
        c = C(.60); c.poly([(-.5, -.5), (.5, -.5), (.5, -.30), (-.5, -.30)], .44); [c.person(-.36 + .18 * i, -.40 + .02 * (i % 2), .62 + .07 * math.sin(i * 2.1), (.18, .40, .26, .50, .16)[i], dress=i in (1, 3), hat=i == 4) for i in range(5)]
    elif kind == 3:                                         # a car on a dirt road
        c = C(.78); c.ridge(.06, .05, .56, g); c.ridge(-.06, .01, .66, g); c.poly([(-.16, -.5), (.34, -.5), (.06, -.06), (.03, -.06)], .76); c.poly([(-.32, -.26), (.22, -.26), (.24, -.12), (.10, -.09), (.03, .03), (-.18, .03), (-.24, -.08), (-.32, -.11)], .20); c.poly([(-.16, -.08), (.05, -.08), (.0, .0), (-.15, .0)], .58); [c.disc(a, -.27, .07, .10) for a in (-.21, .12)]
    elif kind == 4:                                         # a mesa and its shadow
        c = C(.70); c.disc(.26 * sg, .30, .06, .9); c.ridge(-.02, .02, .52, g); c.poly([(-.30, -.04), (.22, -.04), (.17, .20), (.13, .24), (-.20, .23), (-.24, .18)], .34); c.ridge(-.16, .02, .60, g); [c.poly([(a, -.30), (a + .03, -.30), (a + .015, -.16)], .24) for a in (-.4, -.1, .12, .35)]
    elif kind == 5:                                         # two at a table with cups
        c = C(.40); c.poly([(-.12, .02), (.18, .02), (.18, .42), (-.12, .42)], .80); c.person(-.27, -.44, .78, .20, dress=True, arm=.3); c.person(.29, -.44, .82, .30, arm=0, hat=False); c.poly([(-.22, -.16), (.22, -.16), (.24, -.10), (-.24, -.10)], .74); c.poly([(-.02, -.5), (.02, -.5), (.02, -.16), (-.02, -.16)], .5); [c.poly([(a, -.10), (a + .04, -.10), (a + .045, -.04), (a - .005, -.04)], .9) for a in (-.12, .08)]
    elif kind == 6:                                         # a house with a porch
        c = C(.76); c.ridge(-.05, .03, .50, g); c.poly([(-.36, -.24), (.30, -.24), (.30, .08), (-.36, .08)], .82); c.poly([(-.42, .06), (.36, .06), (.20, .30), (-.24, .30)], .30); [c.poly([(a, -.12), (a + .09, -.12), (a + .09, .02), (a, .02)], .16) for a in (-.29, -.13, .15)]; c.poly([(.02, -.24), (.10, -.24), (.10, .02), (.02, .02)], .22); c.poly([(-.5, -.5), (.5, -.5), (.5, -.22), (-.5, -.22)], .60)
    elif kind == 7:                                         # a city street, tall fronts
        c = C(.82); [c.poly([(sg * .5, -.5), (sg * (.5 - .12 * i - .10), -.40 + .07 * i), (sg * (.5 - .12 * i - .10), .5 - .10 * i), (sg * .5, .5)], .20 + .09 * i) for i in (2, 1, 0)]; c.poly([(-sg * .5, -.5), (-sg * .18, -.22), (-sg * .18, .22), (-sg * .5, .5)], .34); c.poly([(-.36, -.5), (.36, -.5), (.06, -.22), (-.06, -.22)], .56); [c.person(-.08 + .11 * i, -.42 + .05 * i, .30, .14) for i in range(2)]
    elif kind == 8:                                         # a wall of canvases being hung
        c = C(.66); [c.poly([(a, b), (a + p, b), (a + p, b + q), (a, b + q)], v) for a, b, p, q, v in ((-.44, .0, .24, .36, .36), (-.16, .06, .30, .26, .82), (.18, -.02, .26, .40, .28))]; c.person(.02, -.46, .62, .20, arm=.9); c.poly([(-.36, -.46), (-.33, -.46), (-.25, .02), (-.28, .02)], .24); c.poly([(-.18, -.46), (-.15, -.46), (-.24, .02), (-.27, .02)], .24)
    elif kind == 9:                                         # a man with a guitar on a step
        c = C(.46); c.poly([(-.18, -.3), (.22, -.3), (.22, .44), (-.18, .44)], .22); c.poly([(-.5, -.5), (.5, -.5), (.5, -.30), (-.5, -.30)], .62); c.person(.0, -.40, .74, .56, hair=.12); c.disc(-.02, -.10, .12, .36); c.disc(-.02, -.10, .035, .08); c.poly([(.06, -.08), (.32, .12), (.30, .15), (.05, -.04)], .26)
    elif kind == 10:                                        # the sea, two on a pier
        c = C(.80); c.poly([(-.5, -.5), (.5, -.5), (.5, .02), (-.5, .02)], .42); c.poly([(-.10, -.5), (.40, -.5), (.12, .02), (.06, .02)], .68); c.person(.10, -.32, .38, .16, dress=True); c.person(.22, -.34, .42, .22); c.disc(-.28, .24, .05, .94)
    elif kind == 11:                                        # hands and brushes in a jar
        c = C(.30); c.poly([(-.5, -.5), (.5, -.5), (.5, -.26), (-.5, -.26)], .52); c.poly([(-.14, -.30), (.14, -.30), (.16, .06), (-.16, .06)], .74); [c.poly([(a, .02), (a + .02, .02), (a * 2.1 + .02, .36), (a * 2.1, .36)], .86 if i % 2 else .60) for i, a in enumerate((-.12, -.07, -.02, .04, .09))]; [c.poly([(a * 2.1 - .015, .34), (a * 2.1 + .035, .34), (a * 2.1 + .01, .45)], .12) for a in (-.12, -.07, -.02, .04, .09)]
    elif kind == 12:                                        # a train
        c = C(.76); c.ridge(-.02, .04, .54, g); c.poly([(-.5, -.5), (.5, -.5), (.5, -.20), (-.5, -.20)], .50); c.poly([(-.44, -.22), (.12, -.22), (.12, .04), (-.44, .04)], .18); c.poly([(.12, -.22), (.40, -.22), (.40, -.02), (.30, .10), (.12, .10)], .12); [c.poly([(a, -.09), (a + .07, -.09), (a + .07, .0), (a, .0)], .74) for a in (-.40, -.29, -.18, -.07)]; [c.disc(a, -.23, .04, .08) for a in (-.36, -.22, .02, .20, .33)]; [c.disc(.32 - .10 * i, .22 + .07 * i, .07 + .02 * i, .88 - .05 * i) for i in range(4)]
    elif kind == 13:                                        # children in a row, a ball
        c = C(.70); c.poly([(-.5, -.5), (.5, -.5), (.5, -.16), (-.5, -.16)], .58); [c.person(-.34 + .17 * i, -.36, .34 + .05 * (i % 3), (.24, .74, .20, .50, .30)[i], dress=i % 2 == 0) for i in range(5)]; c.disc(.18, -.40, .04, .88)
    elif kind == 14:                                        # digging the footings: adobe walls half up
        c = C(.76); c.ridge(.0, .04, .54, g); c.poly([(-.5, -.5), (.5, -.5), (.5, -.14), (-.5, -.14)], .64); [c.poly([(-.42 + .10 * i + .05 * (r % 2), -.30 + .08 * r), (-.33 + .10 * i + .05 * (r % 2), -.30 + .08 * r), (-.33 + .10 * i + .05 * (r % 2), -.23 + .08 * r), (-.42 + .10 * i + .05 * (r % 2), -.23 + .08 * r)], .36 + .05 * ((i + r) % 3)) for r in range(4) for i in range(6 - r)]; c.person(.30, -.36, .56, .22, arm=.5, hat=True)
    elif kind == 15:                                        # a dancer against a curtain
        c = C(.24); [c.poly([(-.5 + .1 * i, -.36), (-.45 + .1 * i, -.36), (-.45 + .1 * i, .5), (-.5 + .1 * i, .5)], .32) for i in range(10)]; c.poly([(-.5, -.5), (.5, -.5), (.5, -.34), (-.5, -.34)], .50); c.person(-.02, -.40, .78, .86, dress=True, arm=1.0)
    elif kind == 16:                                        # a silver trailer
        c = C(.80); c.ridge(.0, .05, .54, g); c.poly([(-.5, -.5), (.5, -.5), (.5, -.16), (-.5, -.16)], .66); c.poly([(-.36, -.24), (.32, -.24), (.36, -.12), (.35, .04), (.28, .14), (-.30, .14), (-.38, .04), (-.40, -.12)], .86); [c.poly([(a, -.06), (a + .13, -.06), (a + .13, .05), (a, .05)], .22) for a in (-.28, .10)]; c.poly([(-.08, -.22), (.03, -.22), (.03, .07), (-.08, .07)], .46); c.disc(-.02, -.25, .05, .1); c.person(-.20, -.42, .36, .2, dress=True)
    elif kind == 18:                                        # a cat on a sill
        c = C(.86); c.ridge(-.06, .05, .70, g); c.poly([(-.5, -.5), (.5, -.5), (.5, -.26), (-.5, -.26)], .28); c.poly([(-.03, -.26), (.03, -.26), (.03, .5), (-.03, .5)], .30); c.poly([(.10, -.26), (.36, -.26), (.35, -.06), (.27, .10), (.16, .10), (.12, -.04)], .16); c.disc(.21, .15, .085, .16); [c.poly([(.21 + k * .02, .19), (.21 + k * .075, .19), (.21 + k * .06, .29)], .16) for k in (-1, 1)]; c.poly([(.33, -.25), (.46, -.38), (.44, -.41), (.30, -.27)], .16)
    elif kind == 19:                                        # someone on a horse
        c = C(.78); c.ridge(-.02, .06, .56, g); c.ridge(-.24, .01, .64, g); c.poly([(-.22, -.10), (.16, -.10), (.18, .06), (.08, .08), (-.20, .06), (-.26, .0)], .26); [c.poly([(a, -.36), (a + .035, -.36), (a + .045, -.08), (a - .005, -.08)], .24) for a in (-.21, -.15, .08, .14)]; c.poly([(.10, .02), (.20, .02), (.32, .24), (.24, .28)], .26); c.poly([(.22, .26), (.32, .24), (.42, .12), (.37, .09)], .26); c.person(-.03, -.12, .52, .58, hat=True)
    elif kind == 20:                                        # a band on a small stage
        c = C(.20); c.poly([(-.5, -.5), (.5, -.5), (.5, -.26), (-.5, -.26)], .46); c.poly([(-.10, .5), (.10, .5), (.34, -.28), (-.34, -.28)], .34); [c.person(a, -.32, h, v, arm=r) for a, h, v, r in ((-.24, .54, .62, .4), (.02, .58, .80, .8), (.26, .52, .56, 0))]; c.disc(.14, -.20, .10, .72); c.poly([(-.31, -.20), (-.12, -.02), (-.10, -.05), (-.29, -.24)], .74)
    elif kind == 21:                                        # an iron bridge
        c = C(.80); c.poly([(-.5, -.5), (.5, -.5), (.5, -.16), (-.5, -.16)], .50); c.poly([(-.5, -.06), (.5, .0), (.5, .05), (-.5, -.01)], .18); [c.poly([(a - .02, -.40), (a + .02, -.40), (a + .02, .36), (a - .02, .36)], .16) for a in (-.24, .24)]; [c.poly([(a, .34), (a + .015, .34), (a + d, .0), (a + d - .015, .0)], .26) for a in (-.24, .24) for d in (-.24, -.12, .12, .24)]
    elif kind == 22:                                        # two friends, heads together
        c = C(.62); [(c.poly([(q * .06, -.5), (q * .48, -.5), (q * .40, -.18), (q * .24, -.08), (q * .12, -.12)][::int(q)], v), c.disc(q * .165, .10, .135, .70, 1.2), c.poly([(q * .165 - .16, .02), (q * .165 - .15, .24), (q * .165, .34), (q * .165 + .15, .24), (q * .165 + .16, .02), (q * .165 + .10, .16), (q * .165 - .10, .16)], h)) for q, v, h in ((-1., .26, .14), (1., .78, .30))]
    elif kind == 23:                                        # a rowing boat on a lake
        c = C(.74); c.ridge(.10, .06, .40, g); c.poly([(-.5, -.5), (.5, -.5), (.5, .06), (-.5, .06)], .62); [c.poly([(-.4 + .1 * i, -.42 + .06 * i), (.1 + .08 * i, -.42 + .06 * i), (.1 + .08 * i, -.41 + .06 * i), (-.4 + .1 * i, -.41 + .06 * i)], .76) for i in range(5)]; c.poly([(-.26, -.10), (.24, -.10), (.16, -.24), (-.18, -.24)], .18); c.person(-.02, -.20, .40, .82, dress=True); c.poly([(.02, -.06), (.38, -.22), (.38, -.24), (.02, -.09)], .24)
    elif kind == 24:                                        # an old man in a hat, close
        c = C(.36); c.poly([(-.40, -.5), (.40, -.5), (.32, -.20), (.12, -.10), (-.12, -.10), (-.32, -.20)], .20); c.poly([(-.06, -.5), (.06, -.5), (.05, -.12), (-.05, -.12)], .84); c.disc(0, .08, .16, .64, 1.25); c.poly([(-.11, .02), (.11, .02), (.08, -.14), (0, -.20), (-.08, -.14)], .82); c.poly([(-.32, .18), (.32, .18), (.17, .25), (.15, .42), (-.15, .42), (-.17, .25)], .13)
    elif kind == 25:                                        # a thing of wire and tin hanging in a loft
        c = C(.68); c.poly([(-.5, -.5), (.5, -.5), (.5, -.30), (-.5, -.30)], .50); [c.poly([(a, .0), (a + .20, .0), (a + .20, .40), (a, .40)], .92) for a in (-.44, .24)]; c.poly([(-.006, .5), (.006, .5), (.006, .18), (-.006, .18)], .1); c.poly([(-.30, .12), (.28, .20), (.28, .185), (-.30, .105)], .1); [c.disc(a, b, r, v) for a, b, r, v in ((-.30, .02, .08, .16), (-.06, -.02, .06, .84), (.12, .06, .05, .14), (.28, .08, .09, .30))]
    elif kind == 26:                                        # a great oak, a bench under it
        c = C(.84); c.ridge(-.20, .02, .60, g); c.poly([(-.05, -.30), (.07, -.30), (.04, .05), (-.02, .05)], .20); [c.disc(a, b, r, v) for a, b, r, v in ((-.18, .14, .17, .30), (.18, .14, .18, .26), (.0, .26, .20, .34), (-.02, .10, .15, .24))]; c.poly([(.14, -.24), (.38, -.24), (.38, -.21), (.14, -.21)], .14); [c.poly([(a, -.33), (a + .015, -.33), (a + .015, -.24), (a, -.24)], .14) for a in (.16, .35)]
    elif kind == 27:                                        # a filling station at night
        c = C(.12); c.poly([(-.5, -.5), (.5, -.5), (.5, -.24), (-.5, -.24)], .30); c.poly([(-.42, .10), (.30, .10), (.34, .20), (-.46, .20)], .86); c.poly([(-.36, -.24), (.02, -.24), (.02, .10), (-.36, .10)], .60); c.poly([(-.30, -.12), (-.08, -.12), (-.08, .04), (-.30, .04)], .94); [c.poly([(a, -.30), (a + .06, -.30), (a + .06, -.06), (a, -.06)], .78) for a in (.12, .23)]; [c.disc(a + .03, -.02, .035, .94) for a in (.12, .23)]; c.disc(.36, .36, .04, .9)
    elif kind == 28:                                        # a ladder against a white wall, a hand painting it dark
        c = C(.82); c.poly([(-.5, -.5), (.5, -.5), (.5, -.36), (-.5, -.36)], .40); c.poly([(-.5, -.30), (-.02, -.30), (.06, .10), (-.12, .34), (-.5, .40)], .22); [c.poly([(a, -.44), (a + .02, -.44), (a + .16, .42), (a + .14, .42)], .5) for a in (.06, .20)]; [c.poly([(.08 + .16 * t, -.42 + .82 * t), (.22 + .16 * t, -.42 + .82 * t), (.22 + .16 * t, -.40 + .82 * t), (.08 + .16 * t, -.40 + .82 * t)], .5) for t in (.1, .28, .46, .64, .82)]; c.person(.20, -.16, .52, .36, arm=0)
    else:                                                   # a door and its light, nobody
        c = C(.18); c.poly([(-.12, -.34), (.18, -.34), (.18, .34), (-.12, .34)], .88); c.poly([(-.12, -.34), (.18, -.34), (.36, -.5), (-.20, -.5)], .62); c.poly([(.18, -.36), (.34, -.44), (.34, .42), (.18, .34)], .34)


def photograph(s, u, z, w, h, kind, seed=0, col=INK, bar=.026, mat=.055, y=0., tilt=0.):
    """framed: a thin black moulding, a wide pale mount, the print"""
    with s.at((u, y, z), pitch=tilt):
        for k in (-1, 1): s.box((0, -.013, k * (h / 2 - bar / 2)), (w, .026, bar), col, ch=.004); s.box((k * (w / 2 - bar / 2), -.013, 0), (bar, .026, h - 2 * bar), col, ch=.004)
        s.box((0, -.006, 0), (w - 2 * bar, .010, h - 2 * bar), PAPER, ch=0)
        m = bar + mat * min(w, h) / .5
        picture(s, 0, 0, w - 2 * m, h - 2 * m, -.0115, kind % 30, seed)


def curling(s, u, z, w, h, kind, seed=0, y=0., tilt=0., pin=(.5, .16, .12, 1.)):
    """an unframed print, white-edged, pinned up"""
    with s.at((u, y, z), pitch=tilt): s.box((0, -.003, 0), (w, .004, h), PAPER, ch=0); picture(s, 0, .004, w - .016, h - .022, -.0055, kind % 30, seed); s.lathe([(0, -.030), (.006, -.028), (.006, -.022), (0, -.020)], pin, 8, 'y', (0, 0, h * .44))


def of_a_light(s, w, h, seed, nx=16, nz=20, y=-.0055, card=True, z0=0.):
    """a print of one point of light somewhere in the dark: over water, in a wood, at a window, on a road. In the plane of a wall, its middle at the origin"""
    g = random.Random(seed * 71 + 5); kind = seed % 7; lx, lz = g.uniform(-.28, .28), g.uniform(.42, .80); hot = g.choice(((1., .86, .56), (1., .92, .74), (.96, .78, .44))); dusk = g.choice(((.10, .13, .20), (.16, .13, .16), (.09, .12, .15), (.20, .14, .11))); q = g.uniform(0, 9)
    def fn(u, v):
        hz = .34 + .05 * math.sin(u * 6 + q); d = math.hypot((u - lx) * w / h, v - lz); k = 1.1 * math.exp(-(d / .045) ** 2) + .42 * math.exp(-(d / .16) ** 2) + .12 * math.exp(-(d / .4) ** 2); b = [c * (.7 + 1.0 * (1 - v) * (v > hz)) for c in dusk]
        if kind == 0 and v < hz: b = [c * .8 for c in dusk]; k = .75 * math.exp(-((u - lx) / (.03 + .10 * (hz - v))) ** 2) * (.5 + .5 * math.sin(v * 95 + q))          # over water
        elif kind == 1 and any(abs(u - e - .02 * math.sin(v * 5 + e * 9)) < .022 + .02 * (1 - v) for e in (-.42, -.21, .06, .30, .45)): b = [.025, .022, .022]; k *= .25   # between trunks
        elif kind == 2: b = [.05, .045, .05] if abs(abs(u) - .30) < .035 or abs(v - .5) < .02 or abs(u) > .33 or v < .2 or v > .9 else b                                       # at a window
        elif kind == 3 and v < hz: b = [.06, .055, .05] if abs(u - lx * (v / hz)) > .30 * (1.05 - v / hz) else [.15, .14, .14]; k = .3 * math.exp(-((u - lx) / .10) ** 2)        # down a road
        elif kind == 4 and v < hz + .12 * abs(math.sin(u * 11 + q)): b = [.05, .06, .05]                                                                                       # behind hills
        elif kind == 5 and (abs(u + .05) < .11 - .10 * max(0, v - .34) and v < .44 or math.hypot(u + .05, (v - .50) * h / w) < .065): b = [.03, .03, .035]; k *= .4             # somebody standing under it
        elif kind == 6 and (abs(v - .30) < .02 or (v < .30 and abs(math.sin(u * 16)) > .93)): b = [.03, .03, .035]                                                              # a fence, a field
        return tuple(b[i] + k * hot[i] for i in range(3))
    if card: s.box((0, -.0028, 0), (w, .004, h), PAPER, ch=0)
    m = .010 if card else 0; low = .012 if card else 0; W, H = w - 2 * m, h - 2 * m - low
    for i in range(nx):
        for j in range(nz):
            c = tuple(min(1., max(.012, k)) for k in fn((i + .5) / nx - .5, (j + .5) / nz)) + (1.,); a, b, p, r = W * (i / nx - .5), W * ((i + 1) / nx - .5), -h / 2 + m + low + H * j / nz, -h / 2 + m + low + H * (j + 1) / nz
            s.add([(a, y, p), (b, y, p), (b, y, r), (a, y, r)], [[0, 1, 2, 3]], c, closed=False)
