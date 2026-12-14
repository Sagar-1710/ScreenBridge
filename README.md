# ScreenBridge

ScreenBridge shows your Android phone on your Windows PC and lets you control it with the
keyboard and mouse. It runs over USB or Wi-Fi and can also open a second, virtual display for
the phone. The app uses scrcpy and ADB, which are included in the app folder.

## Requirements

- Windows 10 or Windows 11 (64-bit).
- An Android phone. Use Android 10 or later for the virtual display mode.
- USB debugging turned on. See the next section.
- USB: a data cable. Some cables only charge the phone and do not work.
- Wi-Fi: the phone and the PC must be in the same network.

## Turn on Developer options and USB debugging

1. On the phone, open **Settings**.
2. Open **About phone**.
3. Tap **Build number** seven times. The phone shows "You are now a developer".
4. Go back to **Settings** and open **System**, then **Developer options**.
   On some phones it is under **Settings > Developer options**.
5. Turn on **USB debugging**.
6. Connect the phone to the PC with a USB cable.
7. The phone shows "Allow USB debugging?". Tap **Allow**.
   Tick "Always allow from this computer" so the question does not come back.

## Connect over USB

1. Start ScreenBridge.
2. Select **USB**.
3. Click **Refresh** and choose your phone in the list.
4. Click **Connect**.
5. Click **Start Mirroring**.

## Connect over Wi-Fi

Use this when USB works at least once. The phone must be in the same network as the PC.

1. Connect the phone with a USB cable and click **Connect**, so the app sees the phone.
2. Select **Wi-Fi**, type the phone IP address, and keep port 5555.
   You can find the IP address under **Settings > About phone > Status** or
   **Settings > Network and internet > Wi-Fi**.
3. Click **Connect**. The app turns on Wi-Fi mode on the phone and connects to it.
4. You can remove the USB cable after the connection is made.

### Android 11 and later: pair with a code

1. On the phone, open **Settings > System > Developer options > Wireless debugging**.
2. Turn on **Wireless debugging**.
3. Tap **Pair device with pairing code**. The phone shows an IP address, a port and a 6-digit code.
4. In ScreenBridge, click **Pair code...** and type the address, port and code.
5. Click **Connect** and use the IP address and port that Wireless debugging shows
   (the port is not always 5555).

## Install from the setup file

1. Double-click `ScreenBridge_Setup.exe`.
2. If Windows shows "Windows protected your PC", click **More info**, then **Run anyway**.
   The installer is not signed, so Windows does not know the publisher.
3. Click **Next** and **Install**. The app is installed for the current user, so Windows
   does not ask for an administrator password.
4. The setup adds a Start Menu shortcut. You can also tick the desktop shortcut.

To remove the app, open **Settings > Apps > Installed apps**, find ScreenBridge and click
**Uninstall**. The Start Menu folder has an uninstall shortcut too.

## Run from source

You need Python 3.11 or later (64-bit). Python 3.12 and 3.13 also work.

```
py -m pip install -r requirements.txt
py main.py
```

Or double-click `run.bat`. It makes a virtual environment in `.venv`, installs the
dependencies and starts the app.

## Build the EXE

Install the build tools one time:

```
py -m pip install pyinstaller==6.22.3
```

Build the folder:

```
py -m PyInstaller build.spec --noconfirm --clean
```

Or double-click `build_exe.bat`. It installs the dependencies, builds the app, copies the
license files and makes the portable ZIP.

The result is `dist\ScreenBridge\ScreenBridge.exe`. The whole `dist\ScreenBridge` folder is
needed. The EXE does not work alone.

## Build the installer

1. Install Inno Setup 6 from https://jrsoftware.org/isdl.php.
2. Build the app folder first (see above).
3. Run:

```
"%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" installer.iss
```

Or double-click `build_installer.bat`.

The installer is written to `installer_output\ScreenBridge_Setup.exe`.

## Portable use

`installer_output\ScreenBridge_Portable.zip` holds the same folder as `dist\ScreenBridge`.
Unpack it anywhere and start `ScreenBridge.exe`. Nothing is installed. Settings are still
saved in `%APPDATA%\ScreenBridge`.

## Troubleshooting

**Windows says "Windows protected your PC" or "Unknown publisher".**
The app and the installer are not digitally signed. Click **More info**, then **Run anyway**.


**The phone says "unauthorized" or the app says the device is unauthorized.**
Unlock the phone and tap **Allow** on the USB debugging question. If no question appears,
turn USB debugging off and on again, or run `adb kill-server` in `resources\adb`, then refresh.

**No device found.**
Try another USB cable and another USB port. Avoid USB hubs. On the phone, set the USB mode to
**File transfer** and not **Charging only**. Then click **Refresh**.

**Wi-Fi connect fails.**
Check that the PC and the phone are in the same network. Allow ADB and ScreenBridge in Windows
Defender Firewall when Windows asks. If the network blocks the connection, use USB.

**The window is black or the picture freezes.**
Close the phone window, then start again. Lower the bit rate and the frame rate on the
**Audio and Video** page. Some phones need H.264 instead of H.265.

**An app does not open on the virtual display.**
Not all apps support a second display. The app stays on the phone screen. Use **Mirror** mode
to show the real phone screen.

**The phone screen stays off.**
Turn off **Turn the phone screen off** on the Control page.

## Logs

The app writes a log to `%APPDATA%\ScreenBridge\screenbridge.log`. The **Logs** page in the
app shows the scrcpy and ADB output.

## Credits and licenses

- **scrcpy** by Genymobile and Romain Vimont, Apache License 2.0:
  https://github.com/Genymobile/scrcpy
- **ADB (Android Debug Bridge)** from the Android SDK Platform-Tools, Google, Apache License 2.0:
  https://developer.android.com/tools/adb
- **Qt 5 and PyQt5**, Qt Company and Riverbank Computing. PyQt5 is GPL-3.0.
- **Inter** font by Rasmus Andersson, SIL Open Font License 1.1.

See `LICENSE` and `THIRD_PARTY_NOTICES.txt` for the full texts.
