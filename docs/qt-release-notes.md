QT 7.5.3.5 for Windows x64

Based on Telegram Desktop 7.5.3 and Tele 33.

- **Private chats** — Right-click Send and choose **Translate**. QT remembers the language for that contact. Choose **Stop translating** to switch it off.
- **Images** — Enable **Offline translation**, then choose **Translate image** in the viewer. **Show original** removes the overlay.
- **Models** — Choose Argos, M2M100 or MADLAD in **QT → Privacy → Translation model**. Use **Back** to keep downloads running.

Outgoing translation runs locally. If translation fails, the draft stays unsent. Normal Telegram cloud drafts still sync. For first-time setup, open **QT → Privacy → Language packs → Set up**. The setup script downloads the engine outside QT’s proxy.

Extract `qt-v7.5.3.5-win64.zip` and open `QT.exe`. QT signs its update manifest. Windows may show an unknown publisher because the executable has no Authenticode signature.
