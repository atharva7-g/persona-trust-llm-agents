"""Teaser v2, timed to the recorded voice-over (voice/teaser_vo_clean.wav, word times in voice/teaser_words.json).
Render: manim -qh --fps 30 teaser2.py Teaser2"""
from pathlib import Path
from manim import *

H = Path(__file__).parent
BG, INK, BLUE, GREY, ACC, GREEN, PURPLE = "#fbf8f2", "#2b2a27", "#184f95", "#9a9893", "#d0643b", "#1f9d6b", "#4b3aa8"
TEAL, ORANGE = "#2b8c80", "#c4731c"
config.background_color = BG
FONT = "Inter"
GAP_AT, GAP = 29.4, 1.6   # 1.6 s of silence is inserted into the voice at 29.4 s so the comparison can be read


def img(name):
    m = ImageMobject(str(H / "assets" / name))
    m.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
    return m


def T(s, size=0.5, color=INK, weight=NORMAL):
    return Text(s, font=FONT, color=color, weight=weight).scale(size)


def person(color=BLUE, r=0.13):
    return VGroup(Circle(r, fill_color=color, fill_opacity=1, stroke_width=0),
                  Arc(r * 1.85, 0, PI, fill_color=color, fill_opacity=1, stroke_width=0).shift(DOWN * r * 2.5))


class Teaser2(Scene):
    def until(self, t):
        if t > GAP_AT:
            t += GAP
        if t > self.renderer.time + 1e-3:
            self.wait(t - self.renderer.time)

    def clear_all(self, rt=0.4):
        if self.mobjects:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=rt)

    def construct(self):
        # 0.0 We built an Indian village of AI agents.
        vmap = img("village_map.png").scale_to_fit_height(5.6).shift(DOWN * 0.35)
        title = T("An Indian village of AI agents", 0.62, weight=SEMIBOLD).to_edge(UP, buff=0.35)
        self.play(FadeIn(vmap, scale=1.04), run_time=0.8)
        self.play(FadeIn(title, shift=DOWN * 0.15), run_time=0.7)
        self.until(3.5)

        # 3.78 Every villager ... built from a real rural respondent to the World Values Survey in India.
        self.play(vmap.animate.scale_to_fit_height(4.4).to_edge(LEFT, buff=0.5).shift(DOWN * 0.3), FadeOut(title), run_time=0.7)
        heads = VGroup(*[person() for _ in range(5)]).arrange(RIGHT, buff=0.22)
        src = T("World Values Survey · India", 0.45, BLUE, SEMIBOLD)
        rows = VGroup(*[T(s, 0.38) for s in ("a real rural respondent", "age, place, family", "schooling, work, religion")]).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        agent = T("→ one language-model agent", 0.4, ACC, SEMIBOLD)
        card = VGroup(heads, src, rows, agent).arrange(DOWN, buff=0.32).next_to(vmap, RIGHT, buff=0.6)
        self.play(LaggedStart(*[GrowFromCenter(h) for h in heads], lag_ratio=0.15), FadeIn(src), run_time=1.0)
        self.until(6.5)
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.1) for r in rows], lag_ratio=0.3), run_time=1.0)
        self.until(8.4)
        self.play(FadeIn(agent, shift=UP * 0.1), run_time=0.5)
        self.until(10.0)

        # 10.36 They live in two tolas,
        self.play(FadeOut(card), vmap.animate.scale_to_fit_height(5.4).move_to(DOWN * 0.45), run_time=0.45)
        w, h = vmap.width, vmap.height
        left = Rectangle(width=w * 0.36, height=h * 0.86, stroke_color=TEAL, stroke_width=6, fill_color=TEAL, fill_opacity=0.12).move_to(vmap.get_center() + LEFT * w * 0.3)
        right = Rectangle(width=w * 0.36, height=h * 0.86, stroke_color=ORANGE, stroke_width=6, fill_color=ORANGE, fill_opacity=0.12).move_to(vmap.get_center() + RIGHT * w * 0.3)
        tdef = VGroup(T("tola", 0.6, ACC, BOLD), T("a neighbourhood within a village", 0.5)).arrange(RIGHT, buff=0.3).to_edge(UP, buff=0.3)
        self.play(Create(left), Create(right), FadeIn(tdef), run_time=0.5)
        self.until(11.5)

        # 11.62 fish at a shared pond,
        fish = img("demo_fishing.png").scale_to_fit_height(5.4).move_to(DOWN * 0.45)
        cap = T("they fish at a shared pond", 0.55, weight=SEMIBOLD).to_edge(UP, buff=0.35)
        self.play(FadeOut(left), FadeOut(right), FadeOut(tdef), FadeOut(vmap), FadeIn(fish), FadeIn(cap), run_time=0.35)
        self.until(12.8)

        # 12.88 lend money to each other,
        a, b = person(TEAL, 0.3), person(ORANGE, 0.3)
        a.move_to(LEFT * 3.2 + DOWN * 0.2); b.move_to(RIGHT * 3.2 + DOWN * 0.2)
        an, bn = T("Radha", 0.45).next_to(a, DOWN, buff=0.75), T("Manoj", 0.45).next_to(b, DOWN, buff=0.75)
        cap2 = T("they lend money to each other", 0.55, weight=SEMIBOLD).to_edge(UP, buff=0.35)
        coin = VGroup(Circle(0.42, fill_color="#e8b33d", fill_opacity=1, stroke_color="#a87814", stroke_width=3), T("Rs 100", 0.32, INK, BOLD))
        coin.move_to(a.get_center() + RIGHT * 0.9 + UP * 0.6)
        self.play(FadeOut(fish), FadeOut(cap), FadeIn(VGroup(a, b, an, bn)), FadeIn(cap2), FadeIn(coin), run_time=0.3)
        x3 = T("× 3", 0.6, ACC, BOLD).move_to(UP * 1.2)
        self.play(coin.animate.move_to(b.get_center() + LEFT * 0.9 + UP * 0.6), FadeIn(x3), run_time=0.45)
        back = VGroup(Circle(0.42, fill_color="#e8b33d", fill_opacity=1, stroke_color="#a87814", stroke_width=3), T("Rs 150", 0.32, INK, BOLD)).move_to(coin)
        self.play(Transform(coin, back), FadeOut(x3), run_time=0.2)
        self.play(coin.animate.move_to(a.get_center() + RIGHT * 0.9 + DOWN * 0.5), run_time=0.4)
        self.until(13.95)

        # 14.0 and answer to a sarpanch, the elected village head.
        dec = img("demo_decide.png").scale_to_fit_height(4.6)
        c3 = img("card_sarpanch.png").scale_to_fit_height(3.0)
        grp = Group(dec, c3).arrange(RIGHT, buff=0.4).shift(DOWN * 0.35)
        cap3 = T("they answer to a sarpanch, the elected village head", 0.5, weight=SEMIBOLD).to_edge(UP, buff=0.35)
        self.play(FadeOut(VGroup(a, b, an, bn, coin, cap2)), FadeIn(grp), FadeIn(cap3), run_time=0.35)
        ring = Circle(0.36, color=ACC, stroke_width=6).move_to(dec.get_center() + UP * dec.height * 0.286 + RIGHT * dec.width * 0.016)
        self.play(Create(ring), run_time=0.5)
        self.until(16.8)

        # 17.1 The engine runs every study.
        self.play(FadeOut(grp), FadeOut(cap3), FadeOut(ring), run_time=0.3)
        ppl = VGroup(*[person(BLUE, 0.1) for _ in range(9)]).arrange_in_grid(3, 3, buff=(0.62, 0.32)).move_to(LEFT * 4.6 + DOWN * 0.3)
        pl = T("People", 0.5, BLUE, SEMIBOLD).next_to(ppl, UP, buff=0.35)
        eng = Circle(1.35, color=PURPLE, stroke_width=6, fill_color="#f1effb", fill_opacity=1).move_to(RIGHT * 0.6 + DOWN * 0.3)
        el = VGroup(T("Village engine", 0.5, PURPLE, BOLD), T("runs every study", 0.34, GREY)).arrange(DOWN, buff=0.12).move_to(eng)
        loop = Arc(1.62, start_angle=-60 * DEGREES, angle=290 * DEGREES, color=PURPLE, stroke_width=4).move_to(eng).add_tip(tip_length=0.2)
        arr = Arrow(ppl.get_right() + RIGHT * 0.2, eng.get_left(), color=BLUE, stroke_width=5, buff=0.1)
        self.play(FadeIn(ppl), FadeIn(pl), run_time=0.4)
        self.play(GrowArrow(arr), DrawBorderThenFill(eng), FadeIn(el), run_time=0.7)
        self.until(18.95)

        # 19.02 Each agent keeps a diary.
        def diary():
            return VGroup(RoundedRectangle(corner_radius=0.04, width=0.34, height=0.44, stroke_color=GREEN, stroke_width=3, fill_color="#e9f6ef", fill_opacity=1),
                          *[Line(LEFT * 0.1, RIGHT * 0.1, color=GREEN, stroke_width=2).shift(UP * (0.1 - 0.1 * i)) for i in range(3)])
        ds = VGroup(*[diary().scale(0.55).next_to(p, RIGHT, buff=0.04) for p in ppl])
        dl = T("each agent keeps a diary", 0.42, GREEN, SEMIBOLD).next_to(ppl, DOWN, buff=0.45)
        self.play(LaggedStart(*[FadeIn(d, scale=0.6) for d in ds], lag_ratio=0.08), FadeIn(dl), run_time=0.9)
        self.until(20.9)

        # 20.98 Together these diaries are the memories of the whole village.
        mem = VGroup(*[diary() for _ in range(3)]).arrange(RIGHT, buff=-0.18).scale(1.6).move_to(RIGHT * 0.6 + UP * 2.6)
        ml = T("Village memory", 0.48, GREEN, BOLD).next_to(mem, RIGHT, buff=0.3)
        up = Arrow(eng.get_top() + LEFT * 0.35, mem.get_bottom() + LEFT * 0.35, color=GREEN, stroke_width=5, buff=0.08)
        dn = Arrow(mem.get_bottom() + RIGHT * 0.35, eng.get_top() + RIGHT * 0.35, color=GREEN, stroke_width=5, buff=0.08)
        wl = T("writes", 0.32, GREEN).next_to(up, LEFT, buff=0.1)
        rl = T("reads next day", 0.32, GREEN).next_to(dn, RIGHT, buff=0.1)
        self.play(ReplacementTransform(ds.copy(), mem), FadeIn(ml), run_time=0.9)
        self.play(GrowArrow(up), GrowArrow(dn), FadeIn(wl), FadeIn(rl), run_time=0.6)
        self.until(23.7)

        # 24.0 In many ways, our AI village is similar to a real one.
        self.clear_all(0.3)
        hd1 = T("Same direction as field studies", 0.56, GREEN, BOLD)
        items = [("Blame goes to whoever acted", "Gasper & Reeves 2011, United States"),
                 ("Trust falls fast and returns slowly", "Slovic 1993"),
                 ("Exchange stays inside caste groups", "Munshi & Rosenzweig 2016, India")]
        same = VGroup(*[VGroup(T("✓", 0.6, GREEN, BOLD), VGroup(T(a, 0.48), T(c, 0.32, GREY)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)).arrange(RIGHT, buff=0.3, aligned_edge=UP)
                        for a, c in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.42)
        VGroup(hd1, same).arrange(DOWN, aligned_edge=LEFT, buff=0.55).move_to(ORIGIN)
        self.play(FadeIn(hd1), run_time=0.3)
        self.play(LaggedStart(*[FadeIn(x, shift=RIGHT * 0.1) for x in same], lag_ratio=0.35), run_time=1.5)
        self.until(27.6)

        # 27.68 But some of our findings are different.  (+ an inserted pause in the voice, see GAP)
        self.clear_all(0.25)
        hd2 = T("Different from Indian field studies", 0.56, ACC, BOLD).move_to(UP * 3.15)
        X = (-6.6, -3.5, 2.2)
        heads = VGroup(T("Field studies in India", 0.36, GREY, SEMIBOLD).move_to([X[1], 2.3, 0], aligned_edge=LEFT),
                       T("Our agents", 0.36, GREY, SEMIBOLD).move_to([X[2], 2.3, 0], aligned_edge=LEFT))
        rows_d = [("Failed monsoon", "Voters punish the ruling party", "Cole, Healy & Werker 2012", "No change in trust in the sarpanch"),
                  ("High caste", "High-caste villagers punish more", "Hoff, Kshetramade & Fehr 2011, Uttar Pradesh", "Agents given a high caste do not"),
                  ("Woman leader", "Rated lower by male villagers", "Beaman et al. 2009, West Bengal", "Trusted slightly more")]
        rows = VGroup()
        for i, (lab, field, cite, ours) in enumerate(rows_d):
            y = 1.25 - i * 1.45
            rows.add(VGroup(T(lab, 0.44, ACC, BOLD).move_to([X[0], y, 0], aligned_edge=LEFT),
                            VGroup(T(field, 0.4), T(cite, 0.3, GREY)).arrange(DOWN, aligned_edge=LEFT, buff=0.1).move_to([X[1], y, 0], aligned_edge=LEFT),
                            T(ours, 0.4, GREEN, SEMIBOLD).move_to([X[2], y + 0.12, 0], aligned_edge=LEFT)))
        seps = VGroup(*[Line([-6.6, 1.25 - i * 1.45 + 0.72, 0], [6.6, 1.25 - i * 1.45 + 0.72, 0], color="#e2ddd2", stroke_width=2) for i in range(3)])
        self.play(FadeIn(hd2), FadeIn(heads), FadeIn(seps), run_time=0.35)
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.1) for r in rows], lag_ratio=0.3), run_time=1.3)
        self.until(29.6)

        # 29.76 For example, Indian field studies find women leaders rated lower.
        self.clear_all(0.3)
        q = T("Same conduct. Only the sarpanch's name changes: a woman or a man.", 0.42, GREY).to_edge(UP, buff=0.4)
        fl = VGroup(T("Indian field study", 0.48, INK, BOLD), T("West Bengal, Beaman et al. 2009", 0.34, GREY),
                    T("women leaders rated lower", 0.46, ACC, SEMIBOLD), Arrow(UP * 0.7, DOWN * 0.7, color=ACC, stroke_width=10, max_tip_length_to_length_ratio=0.35)).arrange(DOWN, buff=0.25).move_to(LEFT * 4.0 + DOWN * 0.2)
        self.play(FadeIn(q), run_time=0.4)
        self.play(FadeIn(fl, shift=UP * 0.1), run_time=0.7)
        self.until(33.2)

        # 33.32 Our agents trust a woman sarpanch slightly more.
        ax = Line(LEFT * 0.2, RIGHT * 4.6, color=INK, stroke_width=2).move_to(RIGHT * 2.4 + DOWN * 1.6)
        unit = 6.0
        hd = VGroup(T("Our agents", 0.48, INK, BOLD), T("trust, woman minus man, out of 10, before she acts", 0.32, GREY)).arrange(DOWN, buff=0.12).move_to(RIGHT * 2.4 + UP * 1.5)
        bars, labs = VGroup(), VGroup()
        for i, (m, v) in enumerate([("Gemma-4", 0.28), ("Qwen3.6", 0.29)]):
            x = 1.2 + i * 2.4
            r = Rectangle(width=1.3, height=v * unit, fill_color=GREEN, fill_opacity=1, stroke_width=0).move_to([x, -1.6, 0], aligned_edge=DOWN)
            bars.add(r)
            labs.add(VGroup(T(f"+{v:.2f}", 0.48, GREEN, BOLD).next_to(r, UP, buff=0.12), T(m, 0.38).move_to([x, -2.0, 0])))
        self.play(FadeIn(hd), Create(ax), run_time=0.4)
        self.play(*[GrowFromEdge(r, DOWN) for r in bars], FadeIn(labs), run_time=0.9)
        self.until(36.2)

        # 36.32 Even their stated views on women as leaders shift with the sarpanch.
        self.play(FadeOut(VGroup(hd, ax, bars, labs)), run_time=0.3)
        vq = VGroup(T('"Men make better political leaders"', 0.44, INK, BOLD), T("1 = agree, 4 = disagree", 0.32, GREY)).arrange(DOWN, buff=0.12).move_to(RIGHT * 2.4 + UP * 1.9)
        u2 = 0.62
        vb, vl = VGroup(), VGroup()
        for i, (lab, lo, hi, c) in enumerate([("woman sarpanch", 3.3, 3.6, GREEN), ("man sarpanch", 2.5, 3.1, GREY)]):
            x = 1.2 + i * 2.4
            mid = (lo + hi) / 2
            r = Rectangle(width=1.3, height=mid * u2, fill_color=c, fill_opacity=1, stroke_width=0).move_to([x, -1.6, 0], aligned_edge=DOWN)
            vb.add(r)
            vl.add(VGroup(T(f"{lo}–{hi}", 0.44, c, BOLD).next_to(r, UP, buff=0.12), T(lab, 0.36).move_to([x, -2.0, 0])))
        ax2 = Line(LEFT * 0.2, RIGHT * 4.6, color=INK, stroke_width=2).move_to(RIGHT * 2.4 + DOWN * 1.6)
        self.play(FadeIn(vq), Create(ax2), run_time=0.3)
        self.play(*[GrowFromEdge(r, DOWN) for r in vb], FadeIn(vl), run_time=0.9)
        self.until(40.6)
        self.clear_all(0.4)
