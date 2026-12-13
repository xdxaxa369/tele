QT 7.5.3.1 for Windows x64

Based on Telegram Desktop 7.5.3 and Tele 33.

**Settings → QT → Privacy → Devices** has three optional controls.

- **Reduce connection details** sends a generic desktop name and the app language. It leaves out the time zone, OS version and CPU type. Restart QT to apply.
- **Require a proxy for Telegram messages** keeps messaging offline without a selected SOCKS5, HTTP or MTProto proxy specified by IP address. Restart QT to apply. Calls, web apps and updates are outside this setting.
- **Hide IP in private calls** uses relays for new one-to-one calls. Calls fail if no relay is available.

QT disables app diagnostic logs, crash reports and freeze dumps, and removes Tele server checks. Existing files, normal chat storage and optional message history stay on the device. Telegram still sees your account and connection timing.

**Update QT** through **Settings → QT → Updates → Check for updates**, then choose **Restart to update**.

**Install on Windows** by extracting `qt-v7.5.3.1-win64.zip` and opening `QT.exe`. QT signs its update manifest. Windows may show an unknown publisher because the executable has no Authenticode signature.
