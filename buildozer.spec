name: Build Android APK

on:
  push:
    branches: [ "main" ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-22.04

    steps:
    - uses: actions/checkout@v4

    - name: Set up Python
      uses: actions/setup-python@v5
      with:
        python-version: '3.11'

    - name: Install system dependencies
      run: |
        sudo apt-get update
        sudo apt-get install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev cmake libffi-dev libssl-dev libltdl-dev

    - name: Install Buildozer
      run: |
        python -m pip install --upgrade pip
        pip install buildozer cython==0.29.36

    # THIS IS THE FINAL FIX: Manually install the correct build-tools
    - name: Manually Install Android Build-Tools
      run: |
        # Create the directory Buildozer expects
        mkdir -p ~/.buildozer/android/platform/android-sdk/tools/bin
        
        # Download the command line tools
        wget -q https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip
        unzip -q commandlinetools-linux-11076708_latest.zip -d ~/.buildozer/android/platform/android-sdk/
        
        # Move to the correct 'tools' folder structure
        mv ~/.buildozer/android/platform/android-sdk/cmdline-tools/* ~/.buildozer/android/platform/android-sdk/tools/
        
        # Accept licenses silently
        yes | ~/.buildozer/android/platform/android-sdk/tools/bin/sdkmanager --licenses || true
        
        # Force install the exact stable build-tools version
        yes | ~/.buildozer/android/platform/android-sdk/tools/bin/sdkmanager "build-tools;30.0.3" || true

    - name: Build with Buildozer
      run: |
        # Clean any previous cache to ensure it uses our manual SDK
        buildozer android clean || true
        buildozer -v android debug

    - name: Upload APK
      uses: actions/upload-artifact@v4
      with:
        name: UbaldeSmartTools-APK
        path: bin/*.apk