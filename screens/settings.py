"""Settings screen for Ubalde Smart Tools."""

from kivy.app import App
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen


class SettingsScreen(Screen):
    """Theme selection backed by SQLite."""

    def __init__(self, theme, database, palette, **kwargs):
        super().__init__(**kwargs)
        self.theme = theme
        self.database = database
        self.palette = palette
        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        with root.canvas.before:
            Color(*theme["background"])
            self.background_rect = RoundedRectangle(pos=root.pos, size=root.size)
        root.bind(pos=self._update_background, size=self._update_background)
        self._background_owner = root

        title = Label(
            text="Settings",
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

        root.add_widget(self._theme_button("Dark Theme", "dark"))
        root.add_widget(self._theme_button("Light Theme", "light"))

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

    def _theme_button(self, text, theme_name):
        button = Button(
            text=text,
            size_hint=(1, None),
            height=dp(56),
            background_normal="",
            background_down="",
            background_color=self.theme["primary"],
            color=self.theme["text"],
            font_size=sp(16),
        )
        button.bind(on_press=lambda *_args: self._change_theme(theme_name))
        return button

    def _change_theme(self, theme_name):
        self.database.set_theme(theme_name)
        self.status.text = f"{theme_name.capitalize()} theme saved."
        app = App.get_running_app()
        if app is not None:
            app.apply_theme(theme_name)

    def _update_background(self, *_args):
        self.background_rect.pos = self._background_owner.pos
        self.background_rect.size = self._background_owner.size
