Tele Sealed is an independent Windows x64 preview based on Tele 29 and Telegram Desktop 7.4.6.

### Install

Download the Windows ZIP and extract the entire `Tele Sealed` folder to a writable location of its own. Open `Tele Sealed.exe` and sign in. The included `TelegramForcePortable` folder holds this copy's accounts and settings. The executable is unsigned. To verify the download, compare the output of `Get-FileHash -Algorithm SHA256 <path-to-zip>` in PowerShell with the published `.sha256` file.

### Try encryption

1. Set a local app passcode and enable **Settings → Tele → Debug → Encrypted messages (experimental)**.
2. In **Saved Messages → ⋯ → Encryption → Encryption keys**, create a device key or restore your password-protected backup. Make a backup before signing out or removing the local passcode.
3. Choose **⋯ → Encryption → Enable automatic encryption**. Type normally, paste a photo, or attach a file. Supported messages decrypt in the chat while Tele is unlocked. Use **Ctrl+F** to search encrypted text locally.
4. For a private chat, both people need a compatible client. Exchange public keys, compare fingerprints through a second trusted channel, then verify them in the **Encryption** menu before enabling automatic encryption.

Telegram can see participants, timing and approximate sizes. The protocol does not provide forward secrecy. Group encryption is outside this preview. [Protocol and test vectors](https://github.com/xdxaxa369/tele/tree/codex/sealed-release/tests/sealed)

### Update

Quit Tele Sealed, back up your encryption keys and replace the executable and `modules` folder with the copies from the new ZIP. Keep your existing `TelegramForcePortable` folder. New Windows previews are distributed here. [Tele Sealed releases](https://github.com/xdxaxa369/tele/releases)
