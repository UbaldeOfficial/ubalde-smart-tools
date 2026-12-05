"""Main entry point for Ubalde Smart Tools."""

from kivy.app import App
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen, ScreenManager

from database import AppDatabase
from screens.home import HomeScreen
from screens.phone_actions import PhoneActionsScreen
from screens.settings import SettingsScreen
from screens.smart_tools import (
    CalculatorScreen,
    QRScannerScreen,
    SmartToolsScreen,
    TranslatorScreen,
)


PALETTE = {
    "dark": {
        "background": (0.055, 0.075, 0.125, 1),
        "card": (0.105, 0.145, 0.220, 1),
        "primary": (0.22, 0.55, 0.95, 1),
        "text": (0.95, 0.97, 1.00, 1),
        "muted": (0.68, 0.72, 0.80, 1),
    },
    "light": {
        "background": (0.96, 0.97, 1.00, 1),
        "card": (1.00, 1.00, 1.00, 1),
        "primary": (0.18, 0.48, 0.86, 1),
        "text": (0.08, 0.12, 0.18, 1),
        "muted": (0.40, 0.44, 0.52, 1),
    },
}


class InformationScreen(Screen):
    """Temporary full-width screen used until a feature module is attached."""

    def __init__(self, title, message, theme, **kwargs):
        super().__init__(**kwargs)
        root = BoxLayout(
            orientation="vertical",
            padding=dp(16),
            spacing=dp(12),
        )
        with root.canvas.before:
            Color(*theme["background"])
            self.background_rect = RoundedRectangle(pos=root.pos, size=root.size)
        root.bind(pos=self._update_background, size=self._update_background)
        self._background_owner = root

        heading = Label(
            text=title,
            font_size=sp(24),
            bold=True,
            color=theme["text"],
            size_hint_y=None,
            height=dp(52),
            halign="left",
            valign="middle",
        )
        heading.bind(size=lambda label, size: setattr(label, "text_size", size))
        message_label = Label(
            text=message,
            font_size=sp(16),
            color=theme["muted"],
            halign="left",
            valign="top",
        )
        message_label.bind(size=lambda label, size: setattr(label, "text_size", size))
        root.add_widget(heading)
        root.add_widget(message_label)
        self.add_widget(root)

    def _update_background(self, *_args):
        self.background_rect.pos = self._background_owner.pos
        self.background_rect.size = self._background_owner.size


class UbaldeSmartToolsApp(App):
    """Kivy application hosting the dashboard and feature screens."""

    def build(self):
        self.database = AppDatabase()
        self.theme_mode = self.database.get_theme()
        self.theme = PALETTE[self.theme_mode]

        outer = BoxLayout(orientation="vertical")
        self.screen_manager = ScreenManager()
        self.outer_layout = outer
        self.screen_manager.add_widget(HomeScreen(name="home", theme=self.theme))
        self.screen_manager.add_widget(PhoneActionsScreen(name="phone_actions", theme=self.theme))
        self.screen_manager.add_widget(SmartToolsScreen(name="smart_tools", theme=self.theme))
        self.screen_manager.add_widget(
            SettingsScreen(
                name="settings",
                theme=self.theme,
                database=self.database,
                palette=PALETTE,
            )
        )
        self.screen_manager.add_widget(CalculatorScreen(name="calculator", theme=self.theme))
        self.screen_manager.add_widget(QRScannerScreen(name="qr_scanner", theme=self.theme))
        self.screen_manager.add_widget(
            TranslatorScreen(name="translator", theme=self.theme, database=self.database)
        )
        outer.add_widget(self.screen_manager)
        self.navigation = self.build_bottom_navigation()
        outer.add_widget(self.navigation)
        return outer

    def apply_theme(self, theme_name):
        self.theme_mode = theme_name
        self.theme = PALETTE[theme_name]

        if hasattr(self, "navigation"):
            self.outer_layout.remove_widget(self.navigation)

        current = self.screen_manager.current
        self.screen_manager.clear_widgets()
        self.screen_manager.add_widget(HomeScreen(name="home", theme=self.theme))
        self.screen_manager.add_widget(PhoneActionsScreen(name="phone_actions", theme=self.theme))
        self.screen_manager.add_widget(SmartToolsScreen(name="smart_tools", theme=self.theme))
        self.screen_manager.add_widget(
            SettingsScreen(
                name="settings",
                theme=self.theme,
                database=self.database,
                palette=PALETTE,
            )
        )
        self.screen_manager.add_widget(CalculatorScreen(name="calculator", theme=self.theme))
        self.screen_manager.add_widget(QRScannerScreen(name="qr_scanner", theme=self.theme))
        self.screen_manager.add_widget(
            TranslatorScreen(name="translator", theme=self.theme, database=self.database)
        )
        self.screen_manager.current = current

        self.navigation = self.build_bottom_navigation()
        self.outer_layout.add_widget(self.navigation)

    def build_bottom_navigation(self):
        navigation = BoxLayout(
            size_hint_y=None,
            height=dp(72),
            spacing=dp(2),
            padding=(dp(4), dp(6)),
        )
        for label, screen_name in (
            ("Home", "home"),
            ("Phone", "phone_actions"),
            ("Tools", "smart_tools"),
            ("Settings", "settings"),
        ):
            button = Button(
                text=label,
                font_size=sp(13),
                background_normal="",
                background_down="",
                background_color=self.theme["card"],
                color=self.theme["text"],
            )
            button.bind(on_press=lambda _button, name=screen_name: self.navigate(name))
            navigation.add_widget(button)
        return navigation

    def navigate(self, screen_name):
        self.screen_manager.current = screen_name


if __name__ == "__main__":
    UbaldeSmartToolsApp().run()
