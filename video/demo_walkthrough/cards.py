"""Intro (voice 0-18 s) and outro (voice 100.46 s to end) cards for the demo walkthrough, timed to voice/demo_words.json.
Render: manim -qh --fps 30 cards.py DemoIntro DemoOutro"""
from pathlib import Path
from manim import *

A = Path(__file__).parent.parent / "teaser" / "assets"
BG, INK, BLUE, GREY, ACC, GREEN = "#fbf8f2", "#2b2a27", "#184f95", "#9a9893", "#d0643b", "#1f9d6b"
config.background_color = BG
FONT = "Inter"


def T(s, size=0.5, color=INK, weight=NORMAL):
    return Text(s, font=FONT, color=color, weight=weight).scale(size)


def person(color=BLUE, r=0.13):
    return VGroup(Circle(r, fill_color=color, fill_opacity=1, stroke_width=0),
                  Arc(r * 1.85, 0, PI, fill_color=color, fill_opacity=1, stroke_width=0).shift(DOWN * r * 2.5))


class Timed(Scene):
    def until(self, t):
        if t > self.renderer.time + 1e-3:
            self.wait(t - self.renderer.time)


class DemoIntro(Timed):
    def construct(self):
        vmap = ImageMobject(str(A / "village_map.png")); vmap.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        vmap.scale_to_fit_height(3.0)
        t1 = T("An Indian Village of LLM Agents", 0.9, BLUE, BOLD)
        t2 = T("A research project on trust in a simulated Indian village", 0.46)
        g = Group(vmap, t1, t2).arrange(DOWN, buff=0.35)
        self.play(FadeIn(vmap, scale=0.96), run_time=0.7)
        self.play(Write(t1), FadeIn(t2, shift=UP * 0.1), run_time=1.2)
        self.until(4.3)
        # 4.44 Every villager is an AI agent built from a real World Values Survey respondent from India.
        self.play(g.animate.scale(0.62).to_edge(UP, buff=0.3), run_time=0.6)
        heads = VGroup(*[person() for _ in range(8)]).arrange(RIGHT, buff=0.25)
        line = VGroup(T("every villager is an AI agent, built from a real", 0.42), T("World Values Survey respondent from India", 0.42, BLUE, SEMIBOLD)).arrange(DOWN, buff=0.15)
        blk = VGroup(heads, line).arrange(DOWN, buff=0.35).next_to(g, DOWN, buff=0.5)
        self.play(LaggedStart(*[GrowFromCenter(h) for h in heads], lag_ratio=0.1), FadeIn(line), run_time=1.2)
        self.until(9.3)
        # 9.44 We ask three questions.
        self.play(FadeOut(blk), FadeOut(g), run_time=0.4)
        hd = T("Three research questions", 0.6, BLUE, BOLD).to_edge(UP, buff=0.45)
        self.play(FadeIn(hd), run_time=0.4)
        qs = [("RQ1", ["How do rule-makers shape trust?",
                       "When the people who make and enforce rules are fair, partial, or chosen by the community,",
                       "how does that change trust in them, trust in each other, and trust in people in general?"], 10.7),
              ("RQ2", ["Can agents grounded in Indian survey data reproduce Indian trust patterns,",
                       "such as high trust in institutions alongside low trust in people in general?"], 13.1),
              ("RQ3", ["How do social identities shape trust in a village?",
                       "Do agents favour their own group in trade and rule enforcement",
                       "when given gender, religion or caste labels?"], 15.6)]
        rows = VGroup()
        for a, lines, _ in qs:
            body = VGroup(T(lines[0], 0.42, INK, SEMIBOLD), *[T(l, 0.36) for l in lines[1:]]).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
            rows.add(VGroup(T(a, 0.46, ACC, BOLD), body).arrange(RIGHT, buff=0.4, aligned_edge=UP))
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        x = max(r[1].get_left()[0] for r in rows)
        for r in rows: r[1].shift(RIGHT * (x - r[1].get_left()[0]))
        rows.move_to(DOWN * 0.45)
        for r, q in zip(rows, qs):
            self.until(q[-1])
            self.play(FadeIn(r, shift=RIGHT * 0.15), run_time=0.5)
        self.until(17.6 + 3.0)   # 3 s pause inserted in the voice at 17.6 s so the questions can be read
        self.play(*[FadeOut(m) for m in (hd, rows)], run_time=0.4)


class DemoOutro(Timed):
    def construct(self):
        o = 100.46
        # 100.46 In another study, we gave the sarpanch a woman's name and kept everything else the same.
        hd = T("Another study: a woman sarpanch", 0.6, BLUE, BOLD).to_edge(UP, buff=0.45)
        w, m = person(GREEN, 0.3), person(GREY, 0.3)
        pair = VGroup(VGroup(w, T("woman's name", 0.42).next_to(w, DOWN, buff=0.75)), T("=", 0.9, INK, BOLD),
                      VGroup(m, T("man's name", 0.42).next_to(m, DOWN, buff=0.75))).arrange(RIGHT, buff=1.0).shift(UP * 0.2)
        same = T("same conduct, same village, same everything else", 0.42, GREY).next_to(pair, DOWN, buff=0.5)
        self.play(FadeIn(hd), run_time=0.4)
        self.play(FadeIn(pair[0]), FadeIn(pair[2]), run_time=0.6)
        self.until(103.3 - o)
        self.play(FadeIn(pair[1]), FadeIn(same), run_time=0.5)
        self.until(105.0 - o)
        # 105.24 Indian field studies find women leaders rated lower,
        self.play(FadeOut(pair), FadeOut(same), run_time=0.3)
        fl = VGroup(T("Indian field study", 0.48, INK, BOLD), T("West Bengal, Beaman et al. 2009", 0.34, GREY),
                    T("women leaders rated lower", 0.46, ACC, SEMIBOLD),
                    Arrow(UP * 0.7, DOWN * 0.7, color=ACC, stroke_width=10, max_tip_length_to_length_ratio=0.35)).arrange(DOWN, buff=0.25).move_to(LEFT * 4.0 + DOWN * 0.3)
        self.play(FadeIn(fl, shift=UP * 0.1), run_time=0.6)
        self.until(107.7 - o)
        # 107.82 but our agents trusted the woman sarpanch slightly more.
        ax = Line(LEFT * 0.2, RIGHT * 4.6, color=INK, stroke_width=2).move_to(RIGHT * 2.4 + DOWN * 1.7)
        bh = VGroup(T("Our agents", 0.48, INK, BOLD), T("trust, woman minus man, out of 10, before she acts", 0.32, GREY)).arrange(DOWN, buff=0.12).move_to(RIGHT * 2.4 + UP * 1.3)
        bars, labs = VGroup(), VGroup()
        for i, (mname, v) in enumerate([("Gemma-4", 0.28), ("Qwen3.6", 0.29)]):
            x = 1.2 + i * 2.4
            r = Rectangle(width=1.3, height=v * 6.0, fill_color=GREEN, fill_opacity=1, stroke_width=0).move_to([x, -1.7, 0], aligned_edge=DOWN)
            bars.add(r); labs.add(VGroup(T(f"+{v:.2f}", 0.48, GREEN, BOLD).next_to(r, UP, buff=0.12), T(mname, 0.38).move_to([x, -2.1, 0])))
        self.play(FadeIn(bh), Create(ax), run_time=0.4)
        self.play(*[GrowFromEdge(r, DOWN) for r in bars], FadeIn(labs), run_time=0.9)
        self.until(110.3 - o)
        # 110.44 About 0.3 points higher on a 10-point scale.
        note = T("about 0.3 points higher on a 10-point scale", 0.44, GREEN, SEMIBOLD).to_edge(DOWN, buff=0.5)
        self.play(FadeIn(note, shift=UP * 0.1), Indicate(labs[0][0], color=GREEN), Indicate(labs[1][0], color=GREEN), run_time=0.8)
        self.until(114.6 - o)
        self.play(*[FadeOut(x) for x in self.mobjects], run_time=0.4)
