from manim import *


class StarterScene(Scene):
    """Minimal starter scene for Creator Mode."""

    def construct(self):
        title = Text("Leap Creator Mode", font_size=44, color=BLUE)
        subtitle = Text(
            "Edit current_scene.py to auto-render",
            font_size=24,
            color=GRAY_B,
        ).next_to(title, DOWN, buff=0.4)

        circle = Circle(radius=1.0, color=TEAL).shift(DOWN * 1.5)

        self.play(Write(title))
        self.play(FadeIn(subtitle, shift=UP * 0.2))
        self.play(Create(circle))
        self.wait(1)
        self.play(FadeOut(title), FadeOut(subtitle), FadeOut(circle))
