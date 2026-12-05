# Ubalde Smart Tools

Ubalde Smart Tools is a modular Kivy application with a dashboard, calculator,
phone actions, QR scanning, text translation, and SQLite theme preferences.

## Run on Windows

Open PowerShell in the project root and activate the included virtual environment:

```powershell
.\.venv311\Scripts\Activate.ps1
python main.py
```

The app also runs with:

```powershell
.\.venv311\Scripts\python.exe main.py
```

QR scanning and Android phone integrations show a Windows fallback. Website
opening works through the default browser and sharing text copies to the Windows
clipboard.

## Buildozer setup in WSL2 Ubuntu

Run these commands from Windows PowerShell:

```powershell
wsl --install -d Ubuntu
Restart-Computer
```

After Windows restarts, open Ubuntu with:

```powershell
wsl -d Ubuntu
```

Inside Ubuntu, copy the project outside `/mnt/d` for faster and more reliable
Buildozer file handling:

```bash
mkdir -p ~/projects
cp -a "/mnt/d/Y3 IT B/PythonAI/pyApp" ~/projects/ubalde-smart-tools
cd ~/projects/ubalde-smart-tools
```

Install Buildozer dependencies:

```bash
sudo apt update
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip \
  autoconf libtool pkg-config zlib1g-dev libncurses5-dev \
  libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev \
  libltdl-dev aidl
python3 -m pip install --upgrade pip setuptools virtualenv
python3 -m pip install --user buildozer cython
export PATH="$HOME/.local/bin:$PATH"
buildozer --version
```

The project already includes `buildozer.spec` with these required settings:

```ini
requirements = python3,kivy,pyjnius,pyzbar,opencv,requests,plyer
android.permissions = CAMERA,INTERNET
android.archs = arm64-v8a
android.api = 33
```

Build the debug APK:

```bash
cd ~/projects/ubalde-smart-tools
buildozer android clean
buildozer -v android debug
```

The APK is generated under `bin/`. Example:

```text
bin/ubalde_smart_tools-0.1-arm64-v8a-debug.apk
```

## Install on a phone

Enable Developer options and USB debugging on the Android phone. Connect it by
USB and run:

```bash
adb devices
adb install -r bin/ubalde_smart_tools-0.1-arm64-v8a-debug.apk
```

If ADB is not available inside WSL, copy the APK to the Windows Downloads folder
and install it through a file manager. Android may ask for permission to install
from unknown sources; approve it for the file manager used to install the APK.
