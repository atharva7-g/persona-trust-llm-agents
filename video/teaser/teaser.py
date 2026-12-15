"""30 s teaser, timed to timings.json (Kokoro voice-over). Render: manim -qh --fps 30 teaser.py Teaser"""
import json
from pathlib import Path
from manim import *

H = Path(__file__).parent
T = json.loads((H / "timings.json").read_text())
BG, INK, BLUE, GREY, ACC = "#fbf8f2", "#2b2a27", "#184f95", "#9a9893", "#d0643b"
config.background_color = BG
FONT = "Inter"


def img(name, **kw):
    m = ImageMobject(str(H / "assets" / name))
    m.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
    return m


class Teaser(Scene):
    def until(self, t):
        if t > self.renderer.time:
            self.wait(t - self.renderer.time)

    def construct(self):
        # 1. The village
        vmap = img("village_map.png").scale_to_fit_height(5.6).shift(DOWN * 0.35)
        title = Text("Every villager is an AI agent", font=FONT, color=INK, weight=SEMIBOLD).scale(0.62).to_edge(UP, buff=0.35)
        self.play(FadeIn(vmap, scale=1.04), run_time=1.0)
        self.play(FadeIn(title, shift=DOWN * 0.15), vmap.animate.scale(1.03), run_time=1.0)
        self.until(T[1]["start"] - 0.3)

        # 2. Built from survey respondents
        self.play(vmap.animate.scale_to_fit_height(4.4).to_edge(LEFT, buff=0.5).shift(DOWN * 0.3),
                  FadeOut(title), run_time=0.8)
        heads = VGroup(*[VGroup(Circle(0.13, fill_color=BLUE, fill_opacity=1, stroke_width=0),
                                Arc(0.24, 0, PI, fill_color=BLUE, fill_opacity=1, stroke_width=0).shift(DOWN * 0.33))
                         for _ in range(5)]).arrange(RIGHT, buff=0.22)
        src = Text("World Values Survey · India", font=FONT, color=BLUE, weight=SEMIBOLD).scale(0.45)
        rows = VGroup(*[Text(s, font=FONT, color=INK).scale(0.38) for s in
                        ("age and place", "family and schooling", "work and religion")]).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        card = VGroup(heads, src, rows).arrange(DOWN, buff=0.35)
        card.next_to(vmap, RIGHT, buff=0.7)
        self.play(LaggedStart(*[GrowFromCenter(h) for h in heads], lag_ratio=0.15), FadeIn(src), run_time=1.2)
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.1) for r in rows], lag_ratio=0.3), run_time=1.3)
        self.until(T[2]["start"] - 0.3)

        # 3. One day
        self.play(FadeOut(card), FadeOut(vmap), run_time=0.6)
        day = img("village_day_panels_partial.png").scale_to_fit_width(12.6).shift(DOWN * 0.1)
        dt = Text("One day: talk, fish, the sarpanch decides, trust", font=FONT, color=INK, weight=SEMIBOLD).scale(0.5).to_edge(UP, buff=0.6)
        self.play(FadeIn(day, shift=UP * 0.2), FadeIn(dt), run_time=0.8)
        w = day.width / 4
        box = SurroundingRectangle(day, color=ACC, stroke_width=4, buff=0.04).stretch_to_fit_width(w * 0.95)
        box.move_to(day.get_left() + RIGHT * w / 2)
        self.play(Create(box), run_time=0.4)
        seg = (T[2]["end"] - self.renderer.time) / 3.3
        for i in range(1, 4):
            self.play(box.animate.move_to(day.get_left() + RIGHT * (w * i + w / 2)), run_time=0.45)
            self.wait(max(seg - 0.45, 0.1))
        self.until(T[3]["start"] - 0.3)

        # 4. Surnames sort partners
        self.play(FadeOut(day), FadeOut(dt), FadeOut(box), run_time=0.5)
        q = Text("Whom do they pick to send money to?", font=FONT, color=INK, weight=SEMIBOLD).scale(0.55).to_edge(UP, buff=0.6)
        base = Line(LEFT * 3.2, RIGHT * 3.2, color=INK, stroke_width=2).shift(DOWN * 1.6)
        unit = 3.0 / 0.15
        vals = [(0.14, "Surnames shown", BLUE), (-0.01, "First names only", GREY)]
        bars, labs, nums = VGroup(), VGroup(), VGroup()
        for i, (v, l, c) in enumerate(vals):
            x = -1.6 + i * 3.2
            b = Rectangle(width=1.6, height=max(abs(v) * unit, 0.06), fill_color=c, fill_opacity=1, stroke_width=0)
            b.move_to([x, -1.6, 0], aligned_edge=DOWN if v >= 0 else UP)
            bars.add(b)
            labs.add(Text(l, font=FONT, color=INK).scale(0.4).move_to([x, -2.3, 0]))
            nums.add(Text(f"{round(v*100):+d}", font=FONT, color=c, weight=SEMIBOLD).scale(0.5).next_to(b, UP, buff=0.12))
        cap = Text("own-group picks per 100, above chance · 40 villages each", font=FONT, color=GREY).scale(0.34).next_to(q, DOWN, buff=0.25)
        self.play(FadeIn(q), Create(base), FadeIn(labs), FadeIn(cap), run_time=0.8)
        self.play(*[GrowFromEdge(b, DOWN) for b in bars], run_time=1.4)
        self.play(FadeIn(nums), run_time=0.5)
        self.until(T[4]["start"] - 0.3)

        # 5. Closing card
        self.play(*[FadeOut(m) for m in (q, base, labs, cap, bars, nums)], run_time=0.6)
        t1 = Text("An Indian Village of LLM Agents", font=FONT, color=BLUE, weight=BOLD).scale(0.85)
        t2 = Text("Trust, rules and identity in a simulated village", font=FONT, color=INK).scale(0.45)
        small = img("village_map.png").scale_to_fit_height(2.2)
        endc = Group(small, t1, t2).arrange(DOWN, buff=0.35).shift(UP * 0.3)
        self.play(FadeIn(small, scale=0.95), Write(t1), run_time=1.4)
        self.play(FadeIn(t2, shift=UP * 0.1), run_time=0.7)
        self.until(T[4]["end"] + 2.0)
        self.play(*[FadeOut(m) for m in (small, t1, t2)], run_time=0.8)
