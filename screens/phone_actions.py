"""Phone Actions screen for Ubalde Smart Tools."""

from kivy.app import App
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

from android_actions import (
    make_phone_call,
    open_bluetooth_settings,
    open_installed_app,
    open_url,
    open_wifi_settings,
    share_text,
)


class PhoneActionsScreen(Screen):
    """Android phone integrations with desktop fallbacks."""

    def __init__(self, theme, **kwargs):
        super().__init__(**kwargs)
        self.theme = theme
        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        with root.canvas.before:
            Color(*theme["background"])
            self.background_rect = RoundedRectangle(pos=root.pos, size=root.size)
        root.bind(pos=self._update_background, size=self._update_background)
        self._background_owner = root

        header = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        header.add_widget(self._button("Back", self.go_back, dp(80)))
        title = Label(
            text="Phone Actions",
            font_size=sp(22),
            bold=True,
            color=theme["text"],
            halign="left",
            valign="middle",
        )
        title.bind(size=lambda label, size: setattr(label, "text_size", size))
        header.add_widget(title)
        root.add_widget(header)

        scroll = ScrollView(do_scroll_x=False)
        content = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(10),
            padding=(0, dp(4)),
        )
        content.bind(minimum_height=content.setter("height"))

        self.app_package = self._text_input("Optional package name, e.g. com.android.chrome")
        content.add_widget(self.app_package)
        content.add_widget(self._button("Open Installed App", self._open_app))

        self.url = self._text_input("https://example.com")
        content.add_widget(self.url)
        content.add_widget(self._button("Open Website", self._open_website))

        self.share = self._text_input("Text to share")
        content.add_widget(self.share)
        content.add_widget(self._button("Share Text", self._share))

        self.number = self._text_input("Phone number")
        content.add_widget(self.number)
        content.add_widget(self._button("Make Phone Call", self._call))

        content.add_widget(self._button("Wi-Fi Settings", lambda *_args: self._set_status(open_wifi_settings())))
        content.add_widget(self._button("Bluetooth Settings", lambda *_args: self._set_status(open_bluetooth_settings())))

        self.status = Label(
            text="",
            color=theme["muted"],
            font_size=sp(15),
            size_hint_y=None,
            height=dp(54),
        )
        content.add_widget(self.status)
        scroll.add_widget(content)
        root.add_widget(scroll)
        self.add_widget(root)

    def _button(self, text, callback, width=None):
        button = Button(
            text=text,
            size_hint=(None if width else 1, None),
            width=width or dp(1),
            height=dp(52),
            background_normal="",
            background_down="",
            background_color=self.theme["primary"],
            color=self.theme["text"],
            font_size=sp(15),
        )
        if width is None:
            button.size_hint_x = 1
        button.bind(on_press=lambda _button, cb=callback: cb())
        return button

    def _text_input(self, hint):
        return TextInput(
            hint_text=hint,
            multiline=False,
            size_hint_y=None,
            height=dp(48),
            background_color=self.theme["card"],
            foreground_color=self.theme["text"],
            hint_text_color=self.theme["muted"],
        )

    def _update_background(self, *_args):
        self.background_rect.pos = self._background_owner.pos
        self.background_rect.size = self._background_owner.size

    def go_back(self):
        app = App.get_running_app()
        if app is not None:
            app.screen_manager.current = "home"

    def _open_app(self):
        self._set_status(open_installed_app(self.app_package.text))

    def _open_website(self):
        self._set_status(open_url(self.url.text))

    def _share(self):
        self._set_status(share_text(self.share.text))

    def _call(self):
        self._set_status(make_phone_call(self.number.text))

    def _set_status(self, message):
        self.status.text = message
