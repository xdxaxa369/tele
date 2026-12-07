# Kept-message regression checks

## Automated checks

Configure this directory with CMake, setting `TDESKTOP_SOURCE_DIR` to a checkout with the QT patches applied and `CMAKE_PREFIX_PATH` to its Qt 6 installation. Build the target and run `ctest --output-on-failure` in the build directory.

The executable runs the production pending-deletion index with two live instances. It interleaves accounts and channel IDs, initializes a new session after teardown, and checks the timeout and capacity boundaries. It also runs the production retention and deadline helpers against on-disk fixtures and the media eligibility function against small test doubles for regular and self-destructing messages. The steps below exercise Telegram’s update delivery, account windows, and encrypted local storage in the client.

## Two windows in one running copy of QT

1. Sign in to disposable accounts A and B in the same QT profile. Open A in the main window, then Ctrl+click B in the account picker to open B in its own window. Use a private test supergroup that both accounts can read. A post in this group has the same chat and message IDs for both accounts.
2. In **Settings → QT → Messages**, turn on **Keep deleted messages** and **Keep after restart**. Set **Keep for** to at least seven days. Select the group in both windows and enable a one-day auto-delete timer before posting the test messages.
3. Post two identifiable messages, one for early deletion and one for natural expiry. Let both windows receive them. Put B in the background with a different chat open. Delete the first message for everyone from a separate device before the day is up.
4. Bring B forward. Open the group in both windows. Each account should show the first message as deleted, including in **⋯ → Deleted messages**. Repeat with A in the background. The second message should also appear as deleted when its original timer expires.
5. Quit QT completely, restart the same profile, and open both accounts again. Both deleted messages should still appear within the chosen local retention period, including after the chat’s one-day timer has passed. Clear one account’s saved history. Verify the other account can still open its copies.
6. Turn **Keep deleted messages** off and repeat with fresh messages. Manually deleted and naturally expired messages should disappear from both chats. With the option back on, verify that a test view-once attachment still follows Telegram’s self-destruct behavior.

Also test a message known only to A, for example a direct message sent to A by a third test account. Delete it and verify that B’s deleted-message list has no copy. When testing an upgrade, use a disposable copy of a profile from the prior release that already contains a manually deleted timed message.
