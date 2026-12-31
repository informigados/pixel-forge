<p align="left">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="static/images/logo-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="static/images/logo-light.png">
    <img src="static/images/logo-light.png" alt="Pixel Forge" width="320">
  </picture>
</p>

A local web app for converting and optimizing images and video on your own machine.

<div align="left">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue.svg"></a>
  <a href="https://www.python.org/"><img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-blue.svg"></a>
  <a href="https://fastapi.tiangolo.com/"><img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-0.162.0-009688.svg"></a>
  <a href="https://github.com/informigados/pixel-forge/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/informigados/pixel-forge/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://deepwiki.com/informigados/pixel-forge"><img alt="DeepWiki" src="docs/assets/deepwiki.svg"></a>
</div>

## 🌐 Overview

Pixel Forge is a local web application to convert and optimize images/videos without uploading files to third-party cloud services.  
It combines a FastAPI backend, FFmpeg/Pillow processing pipelines, and a responsive UI with real-time feedback.

Default content language in the product is **Portuguese (Brazil)**, with additional locale support for **Portuguese (Portugal)**, **English**, and **Spanish**.

The workspace fills the application window. The sidebar becomes a horizontal tab bar on smaller screens. Use **Appearance** in the toolbar to follow the system theme or choose **Light** or **Dark**.

![Pixel Forge image conversion workspace in English, with a navigation sidebar and separate source and output areas](docs/assets/pixel-forge-workspace.png)

## ✨ Key Capabilities

### 🖼️ Image Processing

- Convert between `JPG`, `PNG`, `WEBP`, `AVIF`, `BMP`, `TIFF`, and `ICO`
- Quality controls and optional resize
- Optional metadata removal for privacy workflows
- Upload mode and folder mode
- Before/after comparison with file size details

### 🎬 Video Processing

- Convert using FFmpeg: `MP4`, `MKV`, `WEBM`, `MOV`, `AVI`, `WMV`, `FLV`
- HEVC option (`mp4_hevc`)
- Optional audio removal
- Upload mode and folder mode
- Real-time progress updates over WebSocket

### 🧭 UX and Operations

- Sentinel mode: watch a folder and auto-process new files
- Sentinel output layout: `output/sentinel-mode/originals`, `output/sentinel-mode/processed`, `output/sentinel-mode/errors`
- In-app processing history
- Open output location directly from the interface
- Smart presets for common usage scenarios
- Responsive layout for desktop and mobile

## 🛡️ Reliability and Security Highlights

- Streamed uploads (avoid loading full files in memory)
- Upload limits by file count and file size (configurable via environment variables)
- Temporary file cleanup policy (age + max file count)
- Select external folders with the native picker before using them. Requests may access only approved folders, including the built-in output directory and paths already saved in local settings.
- Filename sanitization
- Security response headers middleware
- Trusted host validation
- Linux folder picker (`/select-folder`) requires a graphical session (`DISPLAY`/`WAYLAND_DISPLAY`)

## 🧱 Tech Stack

- Backend: Python, FastAPI, Uvicorn
- Media: Pillow (native AVIF support), FFmpeg/FFprobe
- Frontend: HTML, locally compiled Tailwind CSS, Font Awesome, vanilla JavaScript
- Tests: Pytest + FastAPI TestClient
- CI: GitHub Actions tests on Windows, Linux and macOS, with package checks for Linux and macOS.

## 🗂️ Project Structure

```text
pixel-forge/
  app/
    main.py
    image_processor.py
    video_processor.py
    utils.py
  frontend/
    tailwind-input.css
  scripts/
    sync-fontawesome-assets.mjs
  static/
    index.html
    images/
    styles/
    vendor/
    temp_compare/
  tests/
  .github/workflows/ci.yml
  requirements-dev.txt
  package.json
  tailwind.config.js
  start.py
  setup_ffmpeg.py
```

## ⚡ Quick Start

### Windows installer

Download the Windows installer from
[GitHub Releases](https://github.com/informigados/pixel-forge/releases).
Requires Windows 10 (1809+) or Windows 11 x64. The installer creates Start menu
and optional desktop shortcuts with the Pixel Forge icon. Installation
does not require administrator privileges. The Microsoft-signed offline WebView2
installer is included and runs only if that runtime is absent.

The application opens in its own resizable window with minimize, maximize,
restore and close controls. Closing the window shuts down its local server and
active video conversions. No terminal or separate browser window is needed.
Python, FFmpeg and Node.js do not need to be installed separately.
The portable executable is also available with the release and requires
WebView2 to be installed already. Use the full installer if it is missing.
The first launch can take a few seconds while the executable extracts its runtime.

Configuration, temporary files and default outputs are stored in
`%LOCALAPPDATA%\PixelForge`, independently of the executable location.
Set `PIXEL_FORGE_DATA_DIR` to use a different data directory.
The existing source-based installation continues to use the project directory.
The `.exe.sha256` release asset lets you verify the download using
`Get-FileHash .\PixelForge-<version>-setup-windows-x64.exe -Algorithm SHA256`
with the version from your download.
The executable is unsigned; Windows may display an unknown publisher notice.
Third-party license texts are also available as a separate release download.

### Prerequisites for running from source

- Python `3.11+`
- FFmpeg and FFprobe for video conversion. Windows can set them up automatically.

### 🪟 Windows

```bat
run.bat
```

`run.bat` already performs bootstrap (dependencies + FFmpeg check/setup) before starting.

### Linux DEB

Download the `linux-amd64.deb` package for Ubuntu x86-64 from [GitHub Releases](https://github.com/informigados/pixel-forge/releases). The package targets Ubuntu 22.04 or later. Install it with your package manager or run `sudo apt install ./PixelForge-1.4.0-linux-amd64.deb` in the download directory. Open **Pixel Forge** from the applications menu. The package starts the local service and opens the default browser. Closing the browser tab leaves the service running, which allows Sentinel to continue monitoring. Use the system monitor or run from a terminal and press Ctrl+C to stop it.

The package manager installs FFmpeg, FFprobe, Zenity and the desktop launcher tools. Data is stored under `$XDG_DATA_HOME/pixel-forge` or `~/.local/share/pixel-forge` by default.

### macOS DMG

Choose `macos-arm64.dmg` for Apple Silicon or `macos-x86_64.dmg` for Intel. Open the image and drag **Pixel Forge** into **Applications**. The app runs in a native window, and its default data directory is `~/Library/Application Support/Pixel Forge`. The public build is ad-hoc signed and has no Apple notarization. See [Apple's guidance on opening downloaded apps](https://support.apple.com/102445) if macOS blocks the launch.

Image conversion works immediately. For video conversion, install FFmpeg and FFprobe with `brew install ffmpeg`. Pixel Forge checks common Homebrew and MacPorts locations when launched from Finder.

### Run from source on Linux or macOS

```bash
chmod +x run.sh
./run.sh
```

`run.sh` creates a project virtual environment and checks for FFmpeg. Install FFmpeg with the system package manager to enable video conversion. The launcher also accepts `--no-browser` for headless use.

### 🛠️ Manual Setup (Any Platform)

```bash
git clone https://github.com/informigados/pixel-forge.git
cd pixel-forge
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
npm install
npm run build:frontend
python start.py
```

On Windows, also install `pip install -r requirements-desktop.txt` when setting
up manually. `run.bat` includes this step. Windows opens in desktop mode by
default; `python start.py --browser` opens in the browser and
`python start.py --no-browser` starts only the local server.

`start.py` checks for FFmpeg and FFprobe. On Windows, source installations can download the tools when they are missing.

The server starts on the first free port in the `8000-8100` range and prints the final URL in the console.

### 🎨 Frontend Asset Build

The repository ships with compiled frontend assets under `static/`, so end users do not need Node.js to run the app.

Use the frontend toolchain only when you want to rebuild local assets:

```bash
npm install
npm run build:frontend
```

This command:

- synchronizes Font Awesome files into `static/vendor/fontawesome`
- recompiles Tailwind CSS into `static/styles/app.css`

## 🧪 Running Tests

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
PIXEL_FORGE_DISABLE_SENTINEL=1 python -m pytest -q
```

PowerShell:

```powershell
$env:PIXEL_FORGE_DISABLE_SENTINEL='1'; python -m pytest -q
```

CI runs `compileall` + `pytest` on:

- Ubuntu (`3.11`, `3.12`, `3.13`)
- Windows (`3.11`, `3.12`, `3.13`)

### Build the Windows executable

On Windows, with Python 3.13:

```powershell
py -3.13 -m venv .venv-build
.venv-build\Scripts\python.exe -m pip install -r requirements.txt -r requirements-desktop.txt -r requirements-build.txt -r requirements-dev.txt
npm ci
npm run build:frontend
.venv-build\Scripts\python.exe setup_ffmpeg.py
.venv-build\Scripts\python.exe -m pytest -q
.venv-build\Scripts\python.exe scripts/build_windows.py
.venv-build\Scripts\python.exe scripts/build_installer.py
```

Install [Inno Setup 6](https://jrsoftware.org/isinfo.php) before building the installer.
`build_installer.py` obtains the offline WebView2 installer from Microsoft and
verifies its Authenticode signature before packaging it. `dist/` contains the
installer, portable executable, SHA-256 checksums and third-party licenses archive.
The brand artwork is in `static/images/`. Use `logo-light.png` on light
backgrounds and `logo-dark.png` on dark backgrounds. Both use the same
aspect ratio. `icon.png` is the source for the web and Windows icons.
User media and configuration are excluded from the build. If reusing manually
installed FFmpeg binaries, also place the upstream `LICENSE` and `README.txt` in
`bin/ffmpeg-license.txt` and `bin/ffmpeg-readme.txt`. Both are included automatically
when `setup_ffmpeg.py` downloads a fresh Windows build.
The **Windows executable** GitHub Actions workflow can generate the same artifact
for future releases via **Run workflow**. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## ⚙️ Configuration (Environment Variables)

The backend supports runtime hardening with environment variables:

- `PIXEL_FORGE_DISABLE_SENTINEL`
- `PIXEL_FORGE_DATA_DIR`
- `PIXEL_FORGE_ALLOWED_DIRECTORIES` for trusted headless folders, separated by `;` on Windows or `:` on Linux/macOS
- `PIXEL_FORGE_MAX_IMAGE_UPLOAD_FILES`
- `PIXEL_FORGE_MAX_VIDEO_UPLOAD_FILES`
- `PIXEL_FORGE_MAX_IMAGE_UPLOAD_BYTES`
- `PIXEL_FORGE_MAX_VIDEO_UPLOAD_BYTES`
- `PIXEL_FORGE_TEMP_MAX_AGE_SECONDS`
- `PIXEL_FORGE_TEMP_MAX_COUNT`
- `PIXEL_FORGE_ALLOW_UNVERIFIED_DOWNLOADS`
- `PIXEL_FORGE_FFMPEG_MACOS_SHA256`
- `PIXEL_FORGE_FFPROBE_MACOS_SHA256`

## 🔌 API Endpoints (Core)

- `GET /` UI entrypoint
- `GET /config` / `POST /config` load/save runtime configuration
- `POST /process` image processing
- `POST /process-video` video processing
- `GET /system-check` ffmpeg/avif capability check
- `GET /preview` secure file preview (allowlisted paths only)
- `POST /open-location` secure folder open (allowlisted paths only)
- `POST /select-folder` opens native folder dialog (GUI environments)
- `WS /ws/{client_id}` real-time progress and sentinel events

## 🔐 Privacy, Security, and Disclosure

- Media is processed locally by design.
- Review [SECURITY.md](SECURITY.md) for vulnerability reporting.
- Repository hygiene blocks local/internal artifacts from being committed (see `.gitignore`).

## 📝 Changelog

### 2026-12-30 (1.4.0)

- Add an Ubuntu x86-64 DEB, plus macOS disk images for Apple Silicon and Intel.
- Validate Unix packages in GitHub Actions with real image and video conversions.
- Use OS-specific data directories and find FFmpeg from Finder or the system package manager.
- Isolate source dependencies in a project virtual environment.

### 2026-12-29 (1.3.0)

- Rebuild the interface to fill the application window, with a desktop sidebar and compact tabs on smaller screens.
- Organize image and video conversion into source and output areas, and simplify history, settings, credits and the footer.
- Add light, dark and system appearance modes with a saved preference. Apply the selected theme to previews, dialogs and notifications.
- Refine keyboard navigation and use localized labels across the four interface languages.

### 2026-12-29 (1.2.1)

- Preserve transparent and partially transparent pixels in indexed and 8-bit grayscale/RGB PNGs when stripping metadata. JPG and BMP conversions composite those pixels onto white.
- Add conversion API regression tests for indexed, grayscale and RGB PNG transparency. Thanks to [CH3SH-LC](https://github.com/CH3SH-LC) for reporting [#1](https://github.com/informigados/pixel-forge/issues/1) and proposing a fix.

### 2026-12-29 (1.2.0)

- Introduce the Pixel Forge logo for light and dark backgrounds and use its icon
  in the browser, desktop application and Windows installer.
- Update the four interface languages, including media comparison, conversion
  feedback and labels used by assistive technology.
- Improve navigation, notifications and branding on narrow screens.

### 2026-11-03 (1.1.1)

- Apply the supplied logo to the interface and supplied icon to the window,
  executable, installer, Start menu, desktop shortcut and browser favicon.
- Open Windows installations in a native WebView2 window with standard controls.
- Close the local server and stop active video conversions when the window closes.
- Use a native folder picker owned by the application window.
- Add a per-user offline installer, WebView2 detection and signature verification.
- Preserve existing configuration and output files across application updates.

### 2026-11-03 (1.1.0)

- First self-contained Windows x64 executable with Python and FFmpeg included.
- Preserve originals and existing outputs; retain upload filenames and avoid collisions.
- Correct EXIF orientation before resize, preserve optional profiles and strip private metadata.
- Fix WEBM encoder options, odd video dimensions and HEVC encoding of tiny frames.
- Correct video failure counts, folder previews and mixed image/video Sentinel processing.
- Fix Sentinel deactivation, modal dismissal, keyboard navigation and image comparison clipping.
- Refine mobile layouts, contrast, focus states and reduced-motion behavior.
- Persist executable configuration outside temporary extraction; save configuration atomically.
- Update runtime dependencies, reject cross-site local operations and validate dimensions.
- Add real media conversion tests and a repeatable Windows build workflow.

### 2026-03-10 (1.0.0)

- Initial release.

## 🤝 Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## 👥 Authors

- [Alex Brito](https://github.com/alexbritodev)
- [INformigados](https://informigados.com.br/)

## 📄 License

This project is licensed under the [MIT License](LICENSE).
