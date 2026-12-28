import json
import os
import traceback
from datetime import datetime

from kivy.app import App
from kivy.base import ExceptionHandler, ExceptionManager
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput


class ShowError(ExceptionHandler):
    shown = False

    def handle_exception(self, error):
        if not self.shown:
            self.shown = True
            text = "".join(traceback.format_exception(
                type(error), error, error.__traceback__))
            Popup(title="Error", content=Label(
                text=text[-1500:],
                text_size=(Window.width * 0.8, None))).open()
        return ExceptionManager.PASS


ExceptionManager.add_handler(ShowError())


def page():
    return BoxLayout(orientation="vertical", padding=10, spacing=8)


def button(text, action, **kwargs):
    btn = Button(text=text, **kwargs)
    btn.bind(on_release=action)
    return btn


class AkashSteelWorkApp(App):

    def build(self):
        Window.softinput_mode = "below_target"
        self.notes_file = os.path.join(self.user_data_dir, "notes.json")
        pages = {
            "Calc": self.calc_page(),
            "Window": self.window_page(),
            "Notes": self.notes_page(),
        }
        root = BoxLayout(orientation="vertical")
        bar = BoxLayout(size_hint_y=0.08)
        body = BoxLayout()

        def show(btn):
            body.clear_widgets()
            body.add_widget(pages[btn.text])

        for name in pages:
            bar.add_widget(button(name, show))
        root.add_widget(bar)
        root.add_widget(body)
        body.add_widget(pages["Calc"])
        return root

    # Calculator
    def calc_page(self):
        layout = page()
        self.display = TextInput(readonly=True, multiline=False,
                                 halign="right", font_size="32sp")
        layout.add_widget(self.display)
        for row in ("789/", "456*", "123-", "C0.+"):
            line = BoxLayout(spacing=5)
            for key in row:
                line.add_widget(button(key, self.press, font_size="24sp"))
            layout.add_widget(line)
        layout.add_widget(button("=", self.equal, font_size="28sp"))
        return layout

    def press(self, btn):
        if btn.text == "C" or self.display.text == "Error":
            self.display.text = ""
        if btn.text != "C":
            self.display.text += btn.text

    def equal(self, btn):
        try:
            self.display.text = str(eval(self.display.text))
        except Exception:
            self.display.text = "Error"

    # Window bill
    def window_page(self):
        layout = page()
        layout.add_widget(Label(text="AKASH STEEL WORK - WINDOW"))
        self.w = TextInput(hint_text="Width (inch)",
                           input_filter="float", multiline=False)
        self.h = TextInput(hint_text="Height (inch)",
                           input_filter="float", multiline=False)
        self.q = TextInput(text="1", hint_text="Quantity",
                           input_filter="int", multiline=False)
        self.r = TextInput(text="550", hint_text="Rate per sq.ft",
                           input_filter="float", multiline=False)
        for box in (self.w, self.h, self.q, self.r):
            layout.add_widget(box)
        layout.add_widget(button("Calculate Bill", self.calculate))
        self.result = Label(text="Result will show here",
                            size_hint_y=2)
        layout.add_widget(self.result)
        layout.add_widget(button("Save to Notes", self.save_bill))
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

    # Notes
    def notes_page(self):
        layout = page()
        self.note = TextInput(hint_text="Write a note here...",
                              size_hint_y=0.25)
        layout.add_widget(self.note)
        layout.add_widget(button("Add Note", self.add_typed,
                                 size_hint_y=0.12))
        scroll = ScrollView()
        self.notes_label = Label(size_hint_y=None, halign="left")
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

    def add_note(self, text):
        notes = self.load_notes()
        now = datetime.now().strftime("%d-%m-%Y %I:%M %p")
        notes.insert(0, f"[{now}]\n{text}")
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


AkashSteelWorkApp().run()

