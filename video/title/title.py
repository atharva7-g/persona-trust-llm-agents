"""Title cards (4 s each) in the teaser's style.
Render: manim -qh --fps 30 title.py TeaserTitle DemoTitle   (add -s for a still PNG of the last frame)"""
from pathlib import Path
from manim import *

A = Path(__file__).parent.parent / "teaser" / "assets"
BG, INK, BLUE, GREY, ACC = "#fbf8f2", "#2b2a27", "#184f95", "#9a9893", "#d0643b"
config.background_color = BG
FONT = "Inter"


class Card(Scene):
    kicker = None

    def construct(self):
        vmap = ImageMobject(str(A / "village_map.png"))
        vmap.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        vmap.scale_to_fit_height(3.0)
        t1 = Text("An Indian Village of LLM Agents", font=FONT, color=BLUE, weight=BOLD).scale(0.9)
        rule = Line(LEFT * 1.2, RIGHT * 1.2, color=ACC, stroke_width=5)
        t2 = Text("Trust, rules and identity in a simulated village", font=FONT, color=INK).scale(0.48)
        parts = [vmap, t1, rule, t2]
        if self.kicker:
            parts.insert(1, Text(self.kicker.upper(), font=FONT, color=ACC, weight=SEMIBOLD).scale(0.36))
        g = Group(*parts).arrange(DOWN, buff=0.32)
        g[-2].shift(DOWN * 0.05)
        self.play(FadeIn(vmap, scale=0.96), run_time=0.9)
        if self.kicker:
            self.play(FadeIn(parts[1], shift=DOWN * 0.1), run_time=0.4)
        self.play(Write(t1), run_time=1.1)
        self.play(Create(rule), FadeIn(t2, shift=UP * 0.1), run_time=0.7)
        self.wait(1.3)


class TeaserTitle(Card):
    pass


class DemoTitle(Card):
    kicker = "Demo walkthrough"
