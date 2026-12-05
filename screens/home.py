"""Home dashboard screen for Ubalde Smart Tools."""

from kivy.app import App
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView


class CardButton(BoxLayout):
    """A touchable rounded dashboard card."""

    def __init__(self, title, subtitle, target, screen_manager, theme, **kwargs):
        super().__init__(
            orientation="vertical",
            size_hint_y=None,
            height=dp(120),
            padding=dp(16),
            spacing=dp(6),
            **kwargs,
        )
        self.target = target
        self.screen_manager = screen_manager
        self.theme = theme

        with self.canvas.before:
            self.card_color = Color(*theme["card"])
            self.card_rect = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(16)],
            )
        self.bind(pos=self._update_card, size=self._update_card)

        title_label = Label(
            text=title,
            font_size=sp(18),
            bold=True,
            color=theme["text"],
            size_hint_y=None,
            height=dp(32),
            halign="left",
            valign="middle",
        )
        title_label.bind(size=lambda label, size: setattr(label, "text_size", size))
        subtitle_label = Label(
            text=subtitle,
            font_size=sp(14),
            color=theme["muted"],
            size_hint_y=None,
            height=dp(48),
            halign="left",
            valign="top",
        )
        subtitle_label.bind(size=lambda label, size: setattr(label, "text_size", size))
        self.add_widget(title_label)
        self.add_widget(subtitle_label)

    def _update_card(self, *_args):
        self.card_rect.pos = self.pos
        self.card_rect.size = self.size

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            app = App.get_running_app()
            if app is not None:
                app.screen_manager.current = self.target
            return True
        return super().on_touch_down(touch)


class HomeScreen(Screen):
    """Modern dashboard with links to all app sections."""

    def __init__(self, theme, **kwargs):
        super().__init__(**kwargs)
        self.theme = theme

        root = BoxLayout(
            orientation="vertical",
            padding=dp(16),
            spacing=dp(12),
        )
        from kivy.graphics import Color as KivyColor
        with root.canvas.before:
            KivyColor(*theme["background"])
            self.background_rect = RoundedRectangle(
                pos=root.pos,
                size=root.size,
                radius=[0],
            )
        self._background_owner = root
        root.bind(pos=self._update_background, size=self._update_background)

        heading = Label(
            text="Ubalde Smart Tools",
            font_size=sp(26),
            bold=True,
            color=theme["text"],
            size_hint_y=None,
            height=dp(52),
            halign="left",
            valign="middle",
        )
        heading.bind(size=lambda label, size: setattr(label, "text_size", size))
        welcome = Label(
            text="Welcome! Choose a tool to get started.",
            font_size=sp(16),
            color=theme["muted"],
            size_hint_y=None,
            height=dp(32),
            halign="left",
            valign="middle",
        )
        welcome.bind(size=lambda label, size: setattr(label, "text_size", size))
        root.add_widget(heading)
        root.add_widget(welcome)

        scroll = ScrollView(do_scroll_x=False)
        cards = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(12),
            padding=(0, dp(4)),
        )
        cards.bind(minimum_height=cards.setter("height"))
        cards.add_widget(CardButton(
            "Phone Actions",
            "Open apps, websites, settings, calls and sharing",
            "phone_actions",
            self.manager,
            theme,
        ))
        cards.add_widget(CardButton(
            "Smart Tools",
            "Calculator, QR scanner and text translator",
            "smart_tools",
            self.manager,
            theme,
        ))
        cards.add_widget(CardButton(
            "Settings",
            "Choose the app theme",
            "settings",
            self.manager,
            theme,
        ))
        scroll.add_widget(cards)
        root.add_widget(scroll)
        self.add_widget(root)

    def _update_background(self, *_args):
        self.background_rect.pos = self._background_owner.pos
        self.background_rect.size = self._background_owner.size
