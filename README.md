<img align="right" src="docs/qt-icon.png" alt="" width="64" height="64">

# QT (Quantum-Tele)

QT is an independent Windows edition of [Tele 32](https://github.com/gettele/desktop/releases/tag/v7.5.1-tele.32), built on Telegram Desktop 7.5.1. It adds optional encryption to private chats and Saved Messages, and runs alongside Tele.

[Windows releases](https://github.com/xdxaxa369/tele/releases) · [Windows build status](https://github.com/xdxaxa369/tele/actions/workflows/qt-windows.yml) · [Full feature list](docs/features.md)

## Highlights

- **Encrypted chats and Saved Messages.** Turn on automatic encryption for a chat, then send text, photos and files from the usual message box. Photos appear in the conversation, and Ctrl+F searches encrypted text on your device.
- **Ghost mode.** Choose whether to send read receipts, show typing or online status, or mark stories as viewed. You can make exceptions for individual chats.
- **Deleted messages and edit history.** Messages QT saw can stay in the chat after deletion. Right-click an edited message to see the versions QT saved. Each account keeps its own local copies, including messages from chats with auto-delete.
- **Extra pins and folders.** Pin more chats and organize them into more folders. Anything beyond Telegram’s limits stays on this device.
- **Inline calculations.** Under **QT → Sending → Calculate with calcmula.app**, enable **Calculate on this device first** and **Inline results after =**. Type `90 mins=` for `1 h 30 min` or `1000 stars=` for `15 USD`, then press Tab to insert the result.

## Get started on Windows

When a build is published, download the `-win64.zip` file under **Assets** on the [releases page](https://github.com/xdxaxa369/tele/releases). Choose **Extract All**, then open **QT.exe**. From v7.5.1.4, use **Settings → QT → Updates → Check for updates**. Turn on **Update automatically** there for background downloads. Restart when QT says the update is ready.

To try encryption, set an app passcode and turn on **Settings → QT → Debug → Encrypted messages (experimental)**. Start in **Saved Messages → ⋯ → Encryption**. For a private chat, both people need a compatible client and must compare key fingerprints through a separate trusted channel. [Encryption setup and key backups](docs/encrypted-messages.md)

[Move from an earlier preview](docs/encrypted-messages.md#moving-from-the-previous-preview) · [Tele credits](https://github.com/gettele/desktop/tree/v7.5.1-tele.32#credits) · [Telegram artwork](https://telegram.org/press#telegram-logos)
