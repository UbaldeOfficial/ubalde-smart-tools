[app]

title = Ubalde Smart Tools
package.name = ubalde_smart_tools
package.domain = org.ubalde

source.dir = .
source.include_exts = py,png,jpg,kv,atlas
source.exclude_dirs = .venv311,.git,__pycache__,bin
source.exclude_patterns = *.pyc,*.pyo

version = 0.1
requirements = python3,kivy,pyjnius,pyzbar,opencv,requests,plyer
android.permissions = CAMERA,INTERNET
android.archs = arm64-v8a

# These three lines are the FIX for the GitHub Action error:
android.api = 33
android.sdk = 30
android.build_tools_version = 30.0.3

android.minapi = 21
android.ndk_api = 21
android.accept_sdk_license = True

orientation = portrait
fullscreen = 0

[buildozer]
log_level = 2
warn_on_root = 1