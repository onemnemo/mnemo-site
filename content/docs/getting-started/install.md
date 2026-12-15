---
title: Install Mnemo
updated: 2026-12-15
---

## Requirements

| System | Needs |
| --- | --- |
| **macOS** | A Mac with Apple silicon |
| **Windows** | 64-bit Windows with the Microsoft Edge WebView2 Runtime |
| **Linux** | 64-bit, Ubuntu 22.04 or newer, or the same libraries on another distribution |

All files are on the [download page](download.html). Each system has an installer and a portable version. Use the installer unless you have a reason not to.

## macOS

### Installer

1. Download `Mnemo.Desktop.V2-osx-arm64-stable-Setup.pkg`.
2. Open it and follow the steps.
3. Open Mnemo from your Applications folder.

The first time you open it, macOS asks whether to open an app downloaded from the internet. Choose **Open**.

### Portable

1. Download `Mnemo-Portable-osx-arm64.zip` and unzip it.
2. Move **Mnemo.app** to your Applications folder.
3. Open it from there.

> **Move it before you open it.** If you open Mnemo.app from Downloads, macOS runs a temporary read-only copy and Mnemo can't update itself.

## Windows

### Installer

1. Download `Mnemo.Desktop.V2-win-x64-stable-Setup.exe`.
2. Open it.
3. If Windows shows "Windows protected your PC", select **More info**, then **Run anyway**.

Windows shows that message because the Windows version is not code-signed yet. You only see it the first time.

### Portable

1. Download `Mnemo-Portable-win-x64.zip`.
2. Right-click it and choose **Extract All**.
3. Open Mnemo from the extracted folder.

### WebView2

Mnemo needs the Microsoft Edge WebView2 Runtime. Windows 11 and up-to-date Windows 10 already have it. On Windows Server, LTSC and other reduced versions of Windows, [install it](https://developer.microsoft.com/microsoft-edge/webview2/) before you start Mnemo.

## Linux

### AppImage

Install the libraries Mnemo needs. On Ubuntu 24.04:

```
sudo apt install libfuse2t64 libwebkit2gtk-4.1-0 libjavascriptcoregtk-4.1-0 libgtk-3-0t64 libnotify4
```

On Ubuntu 22.04:

```
sudo apt install libfuse2 libwebkit2gtk-4.1-0 libjavascriptcoregtk-4.1-0 libgtk-3-0 libnotify4
```

On other distributions, install GTK 3, WebKitGTK 4.1, JavaScriptCoreGTK 4.1, libnotify and FUSE 2. If one is missing, Mnemo names it when it starts.

Then download `Mnemo.Desktop.V2-linux-x64-stable.AppImage`, make it executable and start it:

```
chmod +x Mnemo.Desktop.V2-linux-x64-stable.AppImage
./Mnemo.Desktop.V2-linux-x64-stable.AppImage
```

### Portable

1. Download `Mnemo-Portable-linux-x64.tar.gz`.
2. Extract it and start Mnemo from the extracted folder.

The portable version needs the same libraries as the AppImage, except FUSE.

### The window is blank

Start Mnemo with the DMA-BUF renderer turned off:

```
WEBKIT_DISABLE_DMABUF_RENDERER=1 ./Mnemo.Desktop.V2-linux-x64-stable.AppImage
```

## Verify the download

Each release has a `SHA256SUMS.txt` file. Download it to the same folder as your file, then run:

| System | Command |
| --- | --- |
| **macOS** | `shasum -a 256 -c SHA256SUMS.txt --ignore-missing` |
| **Windows** | `Select-String (Get-FileHash .\<file>).Hash SHA256SUMS.txt` in PowerShell |
| **Linux** | `sha256sum -c --ignore-missing SHA256SUMS.txt` |

## Upgrade from 0.6

Mnemo 0.6 doesn't update to 0.8 or later by itself.

1. Back up your data folder.
2. Install the new version.
3. Open it. Your data is moved over the first time it starts.
