main.py
import json
import os
from datetime import datetime
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.textinput import TextInput

NOTES_FILE = "akash_notes.json"


class AkashApp(TabbedPanel):

  def __init__(self, **kwargs):
    super().__init__(**kwargs)
    self.do_default_tab = False
    self.build_calculator_tab()
    self.build_window_tab()
    self.build_notes_tab()

  # -------- TAB 1: NORMAL CALCULATOR --------
  def build_calculator_tab(self):
    tab = TabbedPanelItem(text="Calc")
    layout = BoxLayout(orientation="vertical", padding=10, spacing=10)

    self.calc_display = TextInput(
        multiline=False,
        readonly=True,
        halign="right",
        font_size=32,
        size_hint_y=0.2,
    )
    layout.add_widget(self.calc_display)

    buttons = [
        ["7", "8", "9", "/"],
        ["4", "5", "6", "*"],
        ["1", "2", "3", "-"],
        ["C", "0", ".", "+"],
    ]

    for row in buttons:
      h_layout = BoxLayout(spacing=5)
      for label in row:
        btn = Button(text=label, font_size=24)
        btn.bind(on_press=self.on_calc_press)
        h_layout.add_widget(btn)
      layout.add_widget(h_layout)

    eq_btn = Button(
        text="=", font_size=28, size_hint_y=0.18, background_color=(0, 0.6, 1, 1)
    )
    eq_btn.bind(on_press=self.on_calc_equal)
    layout.add_widget(eq_btn)

    tab.add_widget(layout)
    self.add_widget(tab)

  def on_calc_press(self, instance):
    if instance.text == "C":
      self.calc_display.text = ""
    else:
      self.calc_display.text += instance.text

  def on_calc_equal(self, instance):
    try:
      result = str(eval(self.calc_display.text))
      self.calc_display.text = result
    except Exception:
      self.calc_display.text = "Error"

  # -------- TAB 2: WINDOW CALCULATOR --------
  def build_window_tab(self):
    tab = TabbedPanelItem(text="Window")
    layout = BoxLayout(orientation="vertical", padding=10, spacing=8)

    self.w_width = TextInput(
        hint_text="Width (inch)", input_filter="float", multiline=False
    )
    self.w_height = TextInput(
        hint_text="Height (inch)", input_filter="float", multiline=False
    )
    self.w_qty = TextInput(
        hint_text="Quantity (default 1)",
        input_filter="int",
        multiline=False,
        text="1",
    )
    self.w_rate = TextInput(
        hint_text="Rate per sq.ft (Rs.)",
        input_filter="float",
        multiline=False,
        text="550",
    )

    layout.add_widget(Label(text="AKASH STEEL WORK - WINDOW", bold=True))
    layout.add_widget(self.w_width)
    layout.add_widget(self.w_height)
    layout.add_widget(self.w_qty)
    layout.add_widget(self.w_rate)

    calc_btn = Button(text="Calculate Bill", background_color=(0, 0.7, 0.3, 1))
    calc_btn.bind(on_press=self.calculate_window)
    layout.add_widget(calc_btn)

    self.w_result = Label(text="Result will show here", size_hint_y=1.2)
    layout.add_widget(self.w_result)

    save_bill_btn = Button(
        text="Save to Notes", background_color=(0.2, 0.5, 0.9, 1)
    )
    save_bill_btn.bind(on_press=self.save_window_to_notes)
    layout.add_widget(save_bill_btn)

    tab.add_widget(layout)
    self.add_widget(tab)

  def calculate_window(self, instance):
    try:
      w = float(self.w_width.text)
      h = float(self.w_height.text)
      q = int(self.w_qty.text or 1)
      r = float(self.w_rate.text or 550)

      single_sqft = (w * h) / 144.0
      total_sqft = single_sqft * q
      total_bill = total_sqft * r

      self.w_result.text = (
          f"Size: {w}\" x {h}\" x {q}\n"
          f"Area: {total_sqft:.2f} sq.ft\n"
          f"Rate: Rs.{r:.2f}/sq.ft\n"
          f"Total Bill: Rs.{total_bill:.2f}"
      )
    except Exception:
      self.w_result.text = "Please enter valid numbers!"

  def save_window_to_notes(self, instance):
    if "Total Bill" in self.w_result.text:
      self.add_note_entry(self.w_result.text)
      self.w_result.text += "\n(Saved to Notes!)"

  # -------- TAB 3: NOTES --------
  def build_notes_tab(self):
    tab = TabbedPanelItem(text="Notes")
    layout = BoxLayout(orientation="vertical", padding=10, spacing=8)

    self.note_input = TextInput(
        hint_text="Write a note here...", size_hint_y=0.25
    )
    layout.add_widget(self.note_input)

    add_btn = Button(
        text="Add Note", size_hint_y=0.12, background_color=(0, 0.6, 0.9, 1)
    )
    add_btn.bind(on_press=self.on_add_note)
    layout.add_widget(add_btn)

    scroll = ScrollView()
    self.notes_list = Label(
        text="", size_hint_y=None, valign="top", halign="left"
    )
    self.notes_list.bind(texture_size=self.notes_list.setter("size"))
    scroll.add_widget(self.notes_list)
    layout.add_widget(scroll)

    self.refresh_notes()
    tab.add_widget(layout)
    self.add_widget(tab)

  def load_notes(self):
    if os.path.exists(NOTES_FILE):
      try:
        with open(NOTES_FILE, "r", encoding="utf-8") as f:
          return json.load(f)
      except Exception:
        return []
    return []

  def add_note_entry(self, text):
    notes = self.load_notes()
    now = datetime.now().strftime("%d-%m-%Y %I:%M %p")
    notes.insert(0, f"[{now}]\n{text}")
    with open(NOTES_FILE, "w", encoding="utf-8") as f:
      json.dump(notes, f)
    self.refresh_notes()

  def on_add_note(self, instance):
    txt = self.note_input.text.strip()
    if txt:
      self.add_note_entry(txt)
      self.note_input.text = ""

  def refresh_notes(self):
    notes = self.load_notes()
    self.notes_list.text = (
        "\n\n---\n\n".join(notes) if notes else "No notes saved yet."
    )


class AkashSteelWorkApp(App):

  def build(self):
    try:
      return AkashApp()
    except Exception:
      import traceback
      from kivy.core.window import Window
      return Label(
          text=traceback.format_exc(),
          text_size=(Window.width, None),
      )


if __name__ == "__main__":
  AkashSteelWorkApp().run()

