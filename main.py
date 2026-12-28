import json
import os
import re
from datetime import datetime

from kivy.app import App
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.utils import get_color_from_hex as hexc

BG = hexc("#FEFAFD")
NUM = hexc("#F5F1DA")
OP = hexc("#E1E7B1")
MAIN = hexc("#666000")
DARK = hexc("#1D1B0E")
NUMBER = r"(\(−[\d.e+-]+\)|\d+\.?\d*|\.\d+)$"


class Pill(Button):
    def __init__(self, action, fill=OP, wide=True, **kwargs):
        kwargs.setdefault("color", DARK)
        super().__init__(background_normal="", background_down="",
                         background_color=(0, 0, 0, 0), **kwargs)
        self.fill, self.wide = fill, wide
        with self.canvas.before:
            self.paint = Color(*fill)
            self.shape = RoundedRectangle()
        self.bind(pos=self.draw, size=self.draw, state=self.draw,
                  on_press=action)

    def draw(self, *args):
        w, h = self.size
        if not self.wide:
            h = min(h * 0.75, w * 0.66 / 1.15)
            w = h * 1.15
        self.shape.size = (w, h)
        self.shape.pos = (self.center_x - w / 2, self.center_y - h / 2)
        self.shape.radius = [h / 2]
        k = 0.82 if self.state == "down" else 1
        self.paint.rgba = [c * k for c in self.fill[:3]] + [self.fill[3]]


def page():
    return BoxLayout(orientation="vertical", padding=12, spacing=10)


def field(**kwargs):
    return TextInput(multiline=False, **kwargs)


def text(value="", **kwargs):
    return Label(text=value, color=DARK, **kwargs)


def solve(expr):
    expr = expr.replace("×", "*").replace("÷", "/").replace("−", "-")
    return eval(expr.rstrip("+-*/"))


def show_number(value):
    return f"{value:.12g}".replace("-", "−", 1) if value < 0 \
        else f"{value:.12g}"


class AkashSteelApp(App):
    title = "Akash Steel Calculator"

    def build(self):
        Window.clearcolor = BG
        Window.softinput_mode = "below_target"
        self.done = False
        self.notes_file = os.path.join(self.user_data_dir, "notes.json")
        pages = {
            "Calc": self.calc_page(),
            "Window": self.window_page(),
            "Notes": self.notes_page(),
        }
        root = FloatLayout()
        photo = os.path.join(self.directory, "background.jpg")
        if os.path.exists(photo):
            root.add_widget(Image(source=photo, fit_mode="cover",
                                  opacity=0.3))
        main = BoxLayout(orientation="vertical")
        bar = BoxLayout(size_hint_y=0.08, padding=6, spacing=6)
        body = BoxLayout()

        def show(btn):
            body.clear_widgets()
            body.add_widget(pages[btn.text])

        for name in pages:
            bar.add_widget(Pill(show, fill=(0, 0, 0, 0), text=name))
        body.add_widget(pages["Calc"])
        main.add_widget(bar)
        main.add_widget(body)
        root.add_widget(main)
        return root

    # Calculator
    def calc_page(self):
        layout = BoxLayout(orientation="vertical", padding=(8, 0, 8, 12))
        self.display = field(readonly=True, halign="right",
                             font_size="56sp", size_hint_y=0.54,
                             padding=(20, 60, 20, 0),
                             background_normal="", background_active="",
                             background_color=(0, 0, 0, 0),
                             foreground_color=DARK)
        layout.add_widget(self.display)
        line_box = Widget(size_hint_y=None, height=2)
        with line_box.canvas:
            Color(0.9, 0.89, 0.9, 1)
            bar = Rectangle()
        line_box.bind(pos=lambda w, v: setattr(bar, "pos", v),
                      size=lambda w, v: setattr(bar, "size", v))
        layout.add_widget(line_box)
        keys = BoxLayout(orientation="vertical", size_hint_y=0.46)
        rows = (("AC", "⌫", "+/−", "÷"),
                ("7", "8", "9", "×"),
                ("4", "5", "6", "−"),
                ("1", "2", "3", "+"),
                ("%", "0", ".", "="))
        for row in rows:
            line = BoxLayout()
            for key in row:
                fill, color = NUM, DARK
                if key in ("AC", "⌫", "+/−", "÷", "×", "−", "+"):
                    fill, color = OP, MAIN
                if key == "=":
                    fill, color = MAIN, (1, 1, 1, 1)
                extra = {"font_name": "DejaVuSans.ttf"} if key == "⌫" else {}
                line.add_widget(Pill(self.press, fill, wide=False,
                                     text=key, color=color,
                                     font_size="30sp", **extra))
            keys.add_widget(line)
        layout.add_widget(keys)
        return layout

    def press(self, btn):
        key, expr = btn.text, self.display.text
        if expr == "Error":
            expr = ""
        if self.done and (key.isdigit() or key == "."):
            expr = ""
        self.done = False
        last = re.search(NUMBER, expr)
        if key == "AC":
            expr = ""
        elif key == "⌫":
            expr = expr[:-1]
        elif key == "=":
            try:
                expr = show_number(solve(expr)) if expr else ""
                self.done = True
            except Exception:
                expr = "Error"
        elif key == "+/−":
            if last and expr == "−" + last[0]:
                expr = last[0]
            elif last and last[0].startswith("(−"):
                expr = expr[:last.start()] + last[0][2:-1]
            elif last:
                expr = expr[:last.start()] + "(−" + last[0] + ")"
        elif key == "%":
            if last:
                try:
                    head = expr[:last.start()]
                    value = solve(last[0])
                    if head.endswith(("+", "−")):
                        value = solve(head) * value / 100
                    else:
                        value = value / 100
                    part = show_number(value)
                    if value < 0:
                        part = "(" + part + ")"
                    expr = head + part
                except Exception:
                    expr = "Error"
        elif key in "÷×−+":
            expr = expr.rstrip("÷×−+")
            if expr:
                expr += key
        elif not expr.endswith(")"):
            number = last[0] if last else ""
            if key == ".":
                if "." not in number:
                    expr += "." if number else "0."
            elif number == "0":
                expr = expr[:-1] + key
            else:
                expr += key
        self.display.text = expr

    # Window bill
    def window_page(self):
        layout = page()
        layout.add_widget(text("AKASH STEEL WORK - WINDOW", bold=True))
        self.w = field(hint_text="Width (inch)", input_filter="float")
        self.h = field(hint_text="Height (inch)", input_filter="float")
        self.q = field(text="1", hint_text="Quantity", input_filter="int")
        self.r = field(text="550", hint_text="Rate per sq.ft",
                       input_filter="float")
        for box in (self.w, self.h, self.q, self.r):
            layout.add_widget(box)
        layout.add_widget(Pill(self.calculate, text="Calculate Bill"))
        self.result = text("Result will show here", size_hint_y=2)
        layout.add_widget(self.result)
        layout.add_widget(Pill(self.save_bill, text="Save to Notes"))
        return layout

    def calculate(self, btn):
        try:
            w, h = float(self.w.text), float(self.h.text)
            q = int(self.q.text or 1)
            r = float(self.r.text or 550)
        except ValueError:
            self.result.text = "Please enter valid numbers!"
            return
        area = w * h / 144 * q
        self.result.text = (
            f"Size: {w} x {h} inch, Qty: {q}\n"
            f"Area: {area:.2f} sq.ft\n"
            f"Rate: Rs.{r:.2f}\n"
            f"Total Bill: Rs.{area * r:.2f}")

    def save_bill(self, btn):
        if "Total Bill" in self.result.text:
            self.add_note(self.result.text)
            self.result.text = "Saved to Notes!"

    # Notes
    def notes_page(self):
        layout = page()
        self.note = TextInput(hint_text="Write a note here...",
                              size_hint_y=0.25)
        layout.add_widget(self.note)
        layout.add_widget(Pill(self.add_typed, text="Add Note",
                               size_hint_y=0.12))
        scroll = ScrollView()
        self.notes_label = text(size_hint_y=None, halign="left")
        self.notes_label.bind(
            width=lambda lbl, w: setattr(lbl, "text_size", (w, None)),
            texture_size=lambda lbl, s: setattr(lbl, "height", s[1]))
        scroll.add_widget(self.notes_label)
        layout.add_widget(scroll)
        self.refresh()
        return layout

    def load_notes(self):
        try:
            with open(self.notes_file, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return []

    def add_note(self, value):
        notes = self.load_notes()
        now = datetime.now().strftime("%d-%m-%Y %I:%M %p")
        notes.insert(0, f"[{now}]\n{value}")
        with open(self.notes_file, "w", encoding="utf-8") as f:
            json.dump(notes, f)
        self.refresh()

    def add_typed(self, btn):
        if self.note.text.strip():
            self.add_note(self.note.text.strip())
            self.note.text = ""

    def refresh(self):
        self.notes_label.text = (
            "\n\n---\n\n".join(self.load_notes())
            or "No notes saved yet.")


AkashSteelApp().run()


