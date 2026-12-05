"""Smart Tools screens for Ubalde Smart Tools."""

from threading import Thread

from kivy.app import App
from kivy.clock import Clock, mainthread
from kivy.core.clipboard import Clipboard
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.utils import platform

from calculator import Calculator
from android_actions import open_url
from translator import TranslationError, translate_text
from database import AppDatabase


def make_button(text, theme, on_press=None, **kwargs):
    """Create a consistently styled rounded button."""
    button = Button(
        text=text,
        font_size=kwargs.pop("font_size", sp(18)),
        color=theme["text"],
        background_normal="",
        background_down="",
        background_color=theme["primary"],
        size_hint=kwargs.pop("size_hint", (1, 1)),
        on_press=on_press,
        **kwargs,
    )
    return button


class CalculatorScreen(Screen):
    """Full calculator interface backed by Calculator."""

    def __init__(self, theme, **kwargs):
        super().__init__(**kwargs)
        self.theme = theme
        self.logic = Calculator()
        self.expression = ""

        root = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(10),
        )
        root.canvas.before.clear()
        with root.canvas.before:
            Color(*theme["background"])
            self.background_rect = RoundedRectangle(pos=root.pos, size=root.size)
        root.bind(pos=self._update_background, size=self._update_background)
        self._background_owner = root

        header = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        back = make_button("Back", theme, on_press=self.go_back, size_hint=(None, 1), width=dp(80))
        title = Label(
            text="Calculator",
            font_size=sp(22),
            bold=True,
            color=theme["text"],
            halign="left",
            valign="middle",
        )
        title.bind(size=lambda label, size: setattr(label, "text_size", size))
        header.add_widget(back)
        header.add_widget(title)
        root.add_widget(header)

        self.display = TextInput(
            text="",
            readonly=True,
            font_size=sp(34),
            halign="right",
            multiline=False,
            size_hint_y=None,
            height=dp(82),
            background_color=theme["card"],
            foreground_color=theme["text"],
            cursor_color=theme["primary"],
            padding=[dp(12), dp(18), dp(12), dp(18)],
        )
        root.add_widget(self.display)

        keypad = BoxLayout(
            orientation="vertical",
            spacing=dp(8),
        )
        rows = [
            ["C", "Back", "%", "÷"],
            ["7", "8", "9", "×"],
            ["4", "5", "6", "-"],
            ["1", "2", "3", "+"],
            ["±", "0", ".", "="],
        ]
        for row in rows:
            row_layout = BoxLayout(spacing=dp(8), size_hint_y=1)
            for index, label_text in enumerate(row):
                if row == rows[-1] and index == 2:
                    pass
                button = make_button(
                    label_text,
                    theme,
                    on_press=self._button_pressed,
                    font_size=sp(20),
                )
                row_layout.add_widget(button)
            keypad.add_widget(row_layout)
        root.add_widget(keypad)
        self.add_widget(root)

    def _update_background(self, *_args):
        self.background_rect.pos = self._background_owner.pos
        self.background_rect.size = self._background_owner.size

    def go_back(self, *_args):
        from kivy.app import App
        app = App.get_running_app()
        if app is not None:
            app.screen_manager.current = "smart_tools"

    def _button_pressed(self, button):
        key = button.text
        if key == "C":
            self.expression = ""
        elif key == "Back":
            self.expression = self.expression[:-1]
        elif key == "±":
            if not self.expression:
                return
            if self.expression.startswith("-"):
                self.expression = self.expression[1:]
            else:
                self.expression = "-" + self.expression
        elif key == "=":
            if self.expression:
                self.expression = self.logic.evaluate(self.expression)
                if self.expression == "Error":
                    self.display.text = "Error"
                    return
        elif key in ("+", "-", "×", "÷", "%", "."):
            if not self.expression and key in ("+", "×", "÷", "%"):
                return
            if key == ".":
                parts = self.expression.replace("+", " ").replace("-", " ").replace("×", " ").replace("÷", " ").replace("%", " ").split()
                if parts and "." in parts[-1]:
                    return
            self.expression += key
        else:
            self.expression += key
        self.display.text = self.expression


class QRScannerScreen(Screen):
    """QR scanner for Android with a clear desktop fallback."""

    def __init__(self, theme, **kwargs):
        super().__init__(**kwargs)
        self.theme = theme
        self.camera = None
        self.scan_event = None
        self.scanned_once = False

        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        with root.canvas.before:
            Color(*theme["background"])
            self.background_rect = RoundedRectangle(pos=root.pos, size=root.size)
        root.bind(pos=self._update_background, size=self._update_background)
        self._background_owner = root

        header = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        header.add_widget(make_button("Back", theme, on_press=self.go_back, size_hint=(None, 1), width=dp(80)))
        header.add_widget(Label(
            text="QR Code Scanner",
            font_size=sp(22),
            bold=True,
            color=theme["text"],
            halign="left",
            valign="middle",
        ))
        root.add_widget(header)

        if platform != "android":
            root.add_widget(Label(
                text="Camera available on Android only",
                font_size=sp(18),
                color=theme["muted"],
                halign="center",
                valign="middle",
            ))
        else:
            from kivy.uix.camera import Camera

            self.camera = Camera(play=True, resolution=(640, 480))
            root.add_widget(self.camera)

            self.result = Label(
                text="Point the camera at a QR code",
                size_hint_y=None,
                height=dp(64),
                color=theme["text"],
                text_size=(None, None),
                halign="center",
                valign="middle",
            )
            root.add_widget(self.result)
            actions = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(8))
            actions.add_widget(make_button("Open link", theme, on_press=self.open_result_link))
            actions.add_widget(make_button("Copy text", theme, on_press=self.copy_result))
            root.add_widget(actions)
            self.result_text = ""

        root.add_widget(BoxLayout())
        self.add_widget(root)

    def on_enter(self, *_args):
        if platform == "android" and self.camera is not None:
            self.camera.play = True
            self.scan_event = Clock.schedule_interval(self.scan_texture, 1.0)

    def on_leave(self, *_args):
        if self.scan_event is not None:
            self.scan_event.cancel()
            self.scan_event = None
        if self.camera is not None:
            self.camera.play = False

    def scan_texture(self, *_args):
        if self.scanned_once or self.camera is None:
            return
        texture = self.camera.texture
        if texture is None:
            return
        try:
            import numpy as np
            from pyzbar import pyzbar

            width, height = texture.size
            pixels = np.asarray(texture.pixels, dtype=np.uint8).reshape((height, width, 4))
            rgb = np.fliplr(pixels[:, :, :3])
            gray = np.mean(rgb, axis=2).astype(np.uint8)
            decoded = pyzbar.decode(gray)
            if not decoded:
                return
            text = decoded[0].data.decode("utf-8", errors="replace")
            self.result_text = text
            self.scanned_once = True
            self.result.text = text
        except Exception as error:
            self.result.text = f"QR decode error: {error}"

    def open_result_link(self, *_args):
        status = open_url(getattr(self, "result_text", ""))
        self.result.text = status

    def copy_result(self, *_args):
        text = getattr(self, "result_text", "")
        if text:
            Clipboard.copy(text)
            self.result.text = "QR text copied to clipboard."

    def go_back(self, *_args):
        app = App.get_running_app()
        if app is not None:
            app.screen_manager.current = "smart_tools"

    def _update_background(self, *_args):
        self.background_rect.pos = self._background_owner.pos
        self.background_rect.size = self._background_owner.size


class TranslatorScreen(Screen):
    """Text translator using MyMemory."""

    LANGUAGES = [
        ("English", "en"),
        ("Spanish", "es"),
        ("French", "fr"),
        ("German", "de"),
        ("Italian", "it"),
        ("Portuguese", "pt"),
        ("Swahili", "sw"),
        ("Arabic", "ar"),
    ]

    def __init__(self, theme, database=None, **kwargs):
        super().__init__(**kwargs)
        self.theme = theme
        self.database = database or AppDatabase()

        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        with root.canvas.before:
            Color(*theme["background"])
            self.background_rect = RoundedRectangle(pos=root.pos, size=root.size)
        root.bind(pos=self._update_background, size=self._update_background)
        self._background_owner = root

        header = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        header.add_widget(make_button("Back", theme, on_press=self.go_back, size_hint=(None, 1), width=dp(80)))
        header.add_widget(Label(
            text="Text Translator",
            font_size=sp(22),
            bold=True,
            color=theme["text"],
            halign="left",
            valign="middle",
        ))
        root.add_widget(header)

        language_row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        language_labels = [label for label, _code in self.LANGUAGES]
        self.source_spinner = Spinner(
            text="English",
            values=language_labels,
            background_normal="",
            background_color=theme["card"],
            color=theme["text"],
        )
        self.target_spinner = Spinner(
            text="Spanish",
            values=language_labels,
            background_normal="",
            background_color=theme["card"],
            color=theme["text"],
        )
        language_row.add_widget(self.source_spinner)
        language_row.add_widget(self.target_spinner)
        root.add_widget(language_row)

        self.source_text = TextInput(
            hint_text="Enter text to translate",
            size_hint_y=None,
            height=dp(110),
            background_color=theme["card"],
            foreground_color=theme["text"],
            hint_text_color=theme["muted"],
        )
        root.add_widget(self.source_text)
        root.add_widget(make_button("Translate", theme, on_press=self.translate, size_hint=(1, None), height=dp(52)))

        self.output = Label(
            text="",
            font_size=sp(17),
            color=theme["text"],
            size_hint_y=None,
            height=dp(100),
            text_size=(None, None),
            halign="left",
            valign="top",
        )
        self.output.bind(size=lambda label, size: setattr(label, "text_size", size))
        root.add_widget(self.output)
        self.status = Label(
            text="",
            color=theme["muted"],
            size_hint_y=None,
            height=dp(48),
        )
        root.add_widget(self.status)
        root.add_widget(BoxLayout())
        self.add_widget(root)

    def _language_code(self, name):
        for label, code in self.LANGUAGES:
            if label == name:
                return code
        return "en"

    def translate(self, *_args):
        text = self.source_text.text.strip()
        if not text:
            self.output.text = ""
            self.status.text = "Enter text to translate."
            return
        source_code = self._language_code(self.source_spinner.text)
        target_code = self._language_code(self.target_spinner.text)
        self.status.text = "Translating..."
        self.output.text = ""

        def worker():
            try:
                translated = translate_text(text, source_code, target_code)
                Clock.schedule_once(lambda _dt: self._translation_success(
                    text, source_code, target_code, translated
                ))
            except TranslationError as error:
                Clock.schedule_once(lambda _dt: self._translation_error(str(error)))
            except Exception as error:
                Clock.schedule_once(lambda _dt: self._translation_error(
                    f"Translation failed: {error}"
                ))

        Thread(target=worker, daemon=True).start()

    @mainthread
    def _translation_success(self, source, source_code, target_code, translated):
        self.output.text = translated
        self.status.text = "Translation complete."
        try:
            self.database.add_translation(source_code, target_code, source, translated)
        except Exception as error:
            self.status.text = f"Translation complete, but history failed: {error}"

    @mainthread
    def _translation_error(self, message):
        self.output.text = ""
        self.status.text = message

    def go_back(self, *_args):
        app = App.get_running_app()
        if app is not None:
            app.screen_manager.current = "smart_tools"

    def _update_background(self, *_args):
        self.background_rect.pos = self._background_owner.pos
        self.background_rect.size = self._background_owner.size


class SmartToolsScreen(Screen):
    """Menu for smart tool features."""

    def __init__(self, theme, **kwargs):
        super().__init__(**kwargs)
        self.theme = theme
        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        with root.canvas.before:
            Color(*theme["background"])
            self.background_rect = RoundedRectangle(pos=root.pos, size=root.size)
        root.bind(pos=self._update_background, size=self._update_background)
        self._background_owner = root

        title = Label(
            text="Smart Tools",
            font_size=sp(24),
            bold=True,
            color=theme["text"],
            size_hint_y=None,
            height=dp(52),
            halign="left",
            valign="middle",
        )
        title.bind(size=lambda label, size: setattr(label, "text_size", size))
        root.add_widget(title)

        calculator = make_button(
            "Calculator",
            theme,
            on_press=self.open_calculator,
            size_hint=(1, None),
            height=dp(64),
        )
        root.add_widget(calculator)

        qr = make_button(
            "QR Code Scanner",
            theme,
            on_press=self.open_qr_scanner,
            size_hint=(1, None),
            height=dp(64),
        )
        root.add_widget(qr)

        translator = make_button(
            "Text Translator",
            theme,
            on_press=self.open_translator,
            size_hint=(1, None),
            height=dp(64),
        )
        root.add_widget(translator)

        self.status = Label(
            text="",
            color=theme["muted"],
            font_size=sp(15),
            size_hint_y=None,
            height=dp(48),
        )
        root.add_widget(self.status)
        root.add_widget(BoxLayout())
        self.add_widget(root)

    def _update_background(self, *_args):
        self.background_rect.pos = self._background_owner.pos
        self.background_rect.size = self._background_owner.size

    def open_calculator(self, *_args):
        from kivy.app import App
        app = App.get_running_app()
        if app is not None:
            app.screen_manager.current = "calculator"

    def open_qr_scanner(self, *_args):
        app = App.get_running_app()
        if app is not None:
            app.screen_manager.current = "qr_scanner"

    def open_translator(self, *_args):
        app = App.get_running_app()
        if app is not None:
            app.screen_manager.current = "translator"
