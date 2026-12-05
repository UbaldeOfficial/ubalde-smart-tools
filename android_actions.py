"""Android-native actions and desktop fallbacks."""

import webbrowser

from kivy.core.clipboard import Clipboard
from kivy.utils import platform


ANDROID_FALLBACK = "Available on Android only"


def open_installed_app(package_name: str = "") -> str:
    """Open an app by package name, or show an Android app chooser."""
    if platform != "android":
        return ANDROID_FALLBACK

    try:
        from jnius import autoclass

        Intent = autoclass("android.content.Intent")
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        package_manager = PythonActivity.mActivity.getPackageManager()

        if package_name.strip():
            launch_intent = package_manager.getLaunchIntentForPackage(package_name.strip())
            if launch_intent is None:
                return "App is not installed or package name is invalid."
            IntentClass = Intent
            PythonActivity.mActivity.startActivity(launch_intent)
        else:
            intent = Intent(Intent.ACTION_MAIN)
            intent.addCategory(Intent.CATEGORY_LAUNCHER)
            chooser = Intent.createChooser(intent, "Open installed app")
            PythonActivity.mActivity.startActivity(chooser)
        return "Opened Android app launcher."
    except Exception as error:
        return f"Could not open app: {error}"


def open_url(url: str) -> str:
    """Validate and open a URL in a browser."""
    url = url.strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        return "Invalid URL. It must start with http:// or https://"

    if platform == "android":
        try:
            from jnius import autoclass

            Intent = autoclass("android.content.Intent")
            Uri = autoclass("android.net.Uri")
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            PythonActivity.mActivity.startActivity(intent)
            return "Opened website."
        except Exception as error:
            return f"Could not open website: {error}"

    try:
        opened = webbrowser.open(url)
        return "Opened website." if opened else "Could not open the default browser."
    except Exception as error:
        return f"Could not open website: {error}"


def share_text(text: str) -> str:
    """Share text on Android or copy it to the desktop clipboard."""
    text = text.strip()
    if not text:
        return "Enter text to share."

    if platform == "android":
        try:
            from jnius import autoclass

            Intent = autoclass("android.content.Intent")
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            intent = Intent(Intent.ACTION_SEND)
            intent.setType("text/plain")
            intent.putExtra(Intent.EXTRA_TEXT, text)
            chooser = Intent.createChooser(intent, "Share text")
            PythonActivity.mActivity.startActivity(chooser)
            return "Opened Android share menu."
        except Exception as error:
            return f"Could not open share menu: {error}"

    try:
        Clipboard.copy(text)
        return "Text copied to clipboard."
    except Exception as error:
        return f"Could not copy text: {error}"


def make_phone_call(phone_number: str) -> str:
    """Open the Android dialer without placing an automatic call."""
    if platform != "android":
        return ANDROID_FALLBACK
    number = phone_number.strip()
    if not number:
        return "Enter a phone number."
    try:
        from jnius import autoclass

        Intent = autoclass("android.content.Intent")
        Uri = autoclass("android.net.Uri")
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        intent = Intent(Intent.ACTION_DIAL, Uri.parse("tel:" + number))
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        PythonActivity.mActivity.startActivity(intent)
        return "Opened phone dialer."
    except Exception as error:
        return f"Could not open dialer: {error}"


def open_wifi_settings() -> str:
    """Open Android Wi-Fi settings."""
    return _open_android_setting("android.settings.WIFI_SETTINGS")


def open_bluetooth_settings() -> str:
    """Open Android Bluetooth settings."""
    return _open_android_setting("android.settings.BLUETOOTH_SETTINGS")


def _open_android_setting(action_name: str) -> str:
    if platform != "android":
        return ANDROID_FALLBACK
    try:
        from jnius import autoclass

        Intent = autoclass("android.content.Intent")
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        intent = Intent(action_name)
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        PythonActivity.mActivity.startActivity(intent)
        return "Opened Android settings."
    except Exception as error:
        return f"Could not open settings: {error}"
