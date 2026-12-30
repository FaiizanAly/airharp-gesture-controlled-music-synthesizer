<a id="top"></a>

<div align="center">

# 🎶 AirHarp

### Turn Your Hands Into Music.

<p>
  Create virtual strings in mid-air, pluck them with your fingertips, and generate music in real time using nothing more than a webcam and your hands.
</p>

<p>
  <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=20&duration=3200&pause=900&color=69F5BA&center=true&vCenter=true&width=520&lines=Create+strings+in+mid-air.;Play+music+with+your+fingertips.;Powered+by+Computer+Vision.;Real-Time+Audio+Synthesis.;No+Physical+Instruments+Required." alt="AirHarp highlights" />
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.12%20(64--bit)-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/MediaPipe-0.10.21-0097A7?style=for-the-badge&logo=google&logoColor=white" alt="MediaPipe" />
  <img src="https://img.shields.io/badge/OpenCV-4.11-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV" />
  <img src="https://img.shields.io/badge/NumPy-1.26.4-013243?style=for-the-badge&logo=numpy&logoColor=white" alt="NumPy" />
  <img src="https://img.shields.io/badge/SoundDevice-0.5.2-69F5BA?style=for-the-badge&labelColor=150F0E" alt="SoundDevice" />
</p>

<p>
  <img src="https://img.shields.io/badge/Platform-Windows%2011%20x64-0078D6?style=flat-square&logo=windows11&logoColor=white" alt="Windows 11" />
  <img src="https://img.shields.io/badge/Domain-Computer%20Vision-06B6D4?style=flat-square" alt="Computer Vision" />
  <img src="https://img.shields.io/badge/Audio-Real--Time%20Synthesis-C5A6FF?style=flat-square" alt="Real-Time Audio" />
  <img src="https://img.shields.io/badge/Privacy-100%25%20Local%20Processing-69F5BA?style=flat-square&labelColor=150F0E" alt="Local Processing" />
</p>

<p>
  <a href="https://lnkd.in/p/gAEgfUS4" target="_blank">
    <img src="https://img.shields.io/badge/%E2%96%B6%EF%B8%8F_Watch_Demo_Video-Click_Here-69F5BA?style=for-the-badge&labelColor=150F0E" alt="Watch Demo Video" />
  </a>
</p>

<p>
  <a href="#-features">✨ Features</a> •
  <a href="#-getting-started">🚀 Getting Started</a> •
  <a href="#-how-to-play">🎮 How to Play</a> •
  <a href="#%EF%B8%8F-configuration-and-performance">⚙️ Configuration</a> •
  <a href="#-how-it-works">🧠 How It Works</a> •
  <a href="#%EF%B8%8F-troubleshooting">🛠️ Troubleshooting</a> •
  <a href="#-developer">👨‍💻 Developer</a>
</p>

</div>

---

## 🎯 About the Project

**AirHarp** is a camera-controlled virtual string instrument built for Windows 11. I started it to explore how real-time hand tracking and procedural audio synthesis could work together so anyone can make music with just a laptop webcam—no MIDI controller, no touchscreen, and no physical instrument required.

Using your webcam, AirHarp tracks both hands in real time. You pinch your thumb and index finger on both hands to stretch a glowing virtual string between them, then open your fingers to suspend it in space. Sweeping any fingertip across that line plucks the string.

Every note is synthesized live from scratch using **Karplus-Strong physical modeling** in NumPy—there are no prerecorded audio samples anywhere in the project. Faster plucks sound louder and brighter, longer strings produce deeper notes, and all video and audio processing stays completely local on your machine.

---

## ✨ Features

| Feature | Description |
| :--- | :--- |
| 🖐️ **Real-Time Hand Tracking** | Tracks up to two hands simultaneously with 21 landmarks per hand using MediaPipe's `VIDEO` mode. |
| 🤏 **Pinch-to-Create Strings** | Pinch both hands together, stretch to set length and angle, and release to suspend a string in space. |
| 🎵 **Dynamic Pitch Mapping** | Maps string length continuously across a 24-note minor pentatonic-style scale (`C-2` to `G-6`). |
| 🎸 **Virtual String Plucking** | Sweep any of your four non-thumb fingertips (`8`, `12`, `16`, `20`) across a string to pluck it. |
| 🔊 **Velocity-Sensitive Audio** | Crossing speed controls both volume and excitation brightness—slow swipes sound soft and warm; fast swipes sound bright and punchy. |
| 🎼 **Karplus-Strong Synthesis** | Procedural fractional-delay plucked-string synthesis in NumPy with zero prerecorded audio samples. |
| 🌈 **Glowing Virtual Strings** | Mint-green suspended strings and lilac draft previews rendered with soft Gaussian glow on a dark canvas. |
| 〰️ **Real-Time String Vibrations** | Plucked strings flash white and animate with a decaying 7 Hz transverse wave. |
| 🎹 **Polyphonic Playback** | Supports up to 12 simultaneous strings and up to 12 active audio voices with smooth voice-stealing. |
| 📊 **Live Performance Telemetry** | Displays real-time FPS, frame age, MediaPipe median/p95 inference latency, audio latency, and queue drops. |
| 🌙 **Minimal Dark Interface** | Clean, distraction-free dark stage with optional dimmed webcam overlay (`V` to toggle). |
| 🔒 **Local and Private Processing** | All inference and audio synthesis run locally; no frames are saved or uploaded. |
| 📷 **Webcam-Based Interaction** | Works with a standard built-in laptop webcam at `640×480` and `30 FPS`. |
| 💻 **Offline Usage After Setup** | Once Python dependencies and the MediaPipe model are installed, no internet connection is required. |

---

## 🗺️ Visual Workflow & Demo

<div align="center">
  <a href="https://lnkd.in/p/gAEgfUS4" target="_blank">
    <img src="https://img.shields.io/badge/%F0%9F%8E%AC_Watch_AirHarp_Demo-View_on_LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="Watch AirHarp Demo" />
  </a>
</div>

<br />

```mermaid
flowchart LR
    A["📷 Webcam Feed<br/>(Mirrored 640×480)"] --> B["🖐️ MediaPipe Tracker<br/>(21 Landmarks × 2 Hands)"]
    B --> C{"🤏 Gesture State<br/>READY / DRAWING / RELEASE"}
    C -->|Pinch & Stretch| D["✨ Suspend String<br/>(Up to 12 Strings)"]
    C -->|Fingertip Crossing| E["🎵 Pluck Event<br/>(Note + Velocity)"]
    D --> F["🌙 Dark Stage UI<br/>(Glow + 7 Hz Wave)"]
    E --> F
    E --> G["🎼 Audio Process<br/>(NumPy Karplus-Strong)"]
    G --> H["🔊 Speakers / Headphones"]
```

---

## 🚀 Getting Started

These instructions are written step by step so you can get AirHarp running even if you have never used Python before.

### 📋 Requirements

- **Operating System:** Windows 11 (64-bit)
- **Python:** [Python 3.12 (64-bit for Windows)](https://www.python.org/downloads/windows/)
- **Hardware:** Working webcam and speakers or headphones
- **Internet:** Required once to download Python packages and the MediaPipe hand-tracking model
- **Git:** Optional (only needed for Method 2)

> [!TIP]
> You can check if Python 3.12 is already installed by opening **PowerShell** and running:
> ```powershell
> py -3.12 --version
> ```
> If you see `Python 3.12.x`, you are ready to go. Otherwise, install the **Windows installer (64-bit)** from [python.org](https://www.python.org/downloads/windows/) and make sure **Add python.exe to PATH** (or the `py` launcher) is enabled during setup.

---

### 📥 Download the Project

#### Method 1 — Download ZIP (Easiest)

1. Open this GitHub repository in your browser.
2. Click the green **`<> Code`** button near the top right.
3. Select **Download ZIP**.
4. Right-click the downloaded `.zip` file and choose **Extract All...**.
5. Open the extracted folder (the one containing `main.py`).
6. Click the folder's address bar, type `powershell`, and press **Enter** to open PowerShell inside that folder.
7. Run the setup steps below.

#### Method 2 — Using Git

If you have Git installed, clone the repository using its GitHub URL and open the folder:

```powershell
git clone <repository-url>
cd AirHarp
```

---

### 🔧 Step-by-Step Installation

Run each command in PowerShell inside the `AirHarp` folder:

**STEP 1 — Verify Python 3.12**

```powershell
py -3.12 --version
```
Confirms that 64-bit Python 3.12 is available via the Windows Python launcher.

**STEP 2 — Create a Virtual Environment**

```powershell
py -3.12 -m venv .venv
```
Creates an isolated `.venv` folder for AirHarp's packages so nothing else on your system is affected.

**STEP 3 — Install Dependencies**

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```
Updates `pip` and installs NumPy, OpenCV, MediaPipe, SoundDevice, and JAX inside `.venv`.

**STEP 4 — Download and Verify the Hand-Tracking Model**

```powershell
.\.venv\Scripts\python.exe model.py
```
Downloads Google's official `hand_landmarker.task` file into `models/` and verifies its SHA-256 checksum.

**STEP 5 — Launch AirHarp**

```powershell
.\.venv\Scripts\python.exe main.py
```
Starts the webcam tracker, audio engine, and dark AirHarp window.

---

### ⚡ Quick Start

Copy and paste all first-time setup commands in one go:

```powershell
py -3.12 --version
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe model.py
.\.venv\Scripts\python.exe main.py
```

---

## ▶️ Running AirHarp Again

Once you have completed the initial setup, **you do not need to reinstall Python, dependencies, or the model again.**

Whenever you want to play, simply open PowerShell in the `AirHarp` folder and run:

```powershell
.\.venv\Scripts\python.exe main.py
```

---

## 🎮 How to Play

1. **📷 Position Your Webcam** — Sit in front of your webcam with diffuse front lighting and a plain background so your hands are clearly visible.
2. **🖐️ Show Both Hands** — Hold both hands in frame with palms facing the camera until AirHarp draws 21 landmarks on each hand.
3. **🤏 Pinch Your Fingers** — Bring your thumb and index fingertip together on **both** hands until the status changes to `DRAWING`.
4. **↔️ Stretch the Virtual String** — Move your hands apart to adjust the string's length, angle, and target note.
   - **Longer strings** produce **lower notes**.
   - **Shorter strings** produce **higher notes**.
5. **✨ Release the String** — Open your fingers on either hand to lock the string in place, then open both hands to return to `READY`. (Strings shorter than 14% of the frame height are discarded.)
6. **🎵 Pluck the String** — Sweep your index, middle, ring, or pinky fingertip across the suspended string to play it. (The thumb is reserved for drawing.)
   - **Faster swipes** produce **louder, brighter** plucks.
   - **Slower swipes** produce **softer, warmer** plucks.
7. **🎶 Create Your Own Music** — Add up to **12 strings** on screen and play them together. Adding a 13th string replaces the oldest one. Existing strings stay suspended even if you lower your hands, and you can undo or clear them anytime.

---

### ⌨️ Keyboard Controls

| Key | Action | Description |
| :---: | :--- | :--- |
| <kbd>U</kbd> | **Undo Last String** | Removes the most recently created string while letting active audio decay. |
| <kbd>C</kbd> | **Clear All Strings** | Removes all suspended strings from the stage. |
| <kbd>V</kbd> | **Toggle Video** | Hides or shows the dimmed webcam feed behind the dark canvas (tracking stays active). |
| <kbd>Space</kbd> | **Test Audio** | Plays a `C-4` test pluck to verify speaker output. |
| <kbd>Q</kbd> | **Quit Application** | Cleanly stops tracking, audio, and closes the window. |
| <kbd>Esc</kbd> | **Exit Application** | Cleanly stops tracking, audio, and closes the window. |

---

## 🧠 How It Works

AirHarp separates **camera capture**, **vision inference + gesture logic**, **UI rendering**, and **audio synthesis** so the audio stream never waits on webcam frames or window drawing:

1. **Webcam Frame Capture (`tracker.py`):** A dedicated camera thread reads mirrored BGR frames (`640×480` by default) and stamps each with a monotonic timestamp, overwriting the latest-frame slot without blocking.
2. **MediaPipe Hand Landmarker (`tracker.py`):** A dedicated vision thread runs MediaPipe's `HandLandmarker` in `RunningMode.VIDEO` with strictly increasing millisecond timestamps, returning 21 normalized 2D landmarks for up to two hands. Hands are matched to slots `H1`/`H2` by minimum wrist displacement.
3. **Gesture State Machine (`strings.py`):**
   - **Pinch Detection:** Tracks the normalized thumb-to-index distance with a debounced Schmitt trigger (`READY` → `DRAWING` → `RELEASE BOTH`).
   - **Crossing Detection:** Converts each fingertip (`8`, `12`, `16`, `20`) into the string's local coordinate frame, requires a clean side-to-side crossing within the segment endpoints, measures crossing speed, and enforces a 110 ms per-string cooldown to prevent double-triggers.
   - **Length-to-Pitch Mapping:** Maps string length to 24 evenly spaced centers across a 5-note-per-octave scale (`C`, `D`, `Eb`, `G`, `Ab`) from `C-2` (`65.41 Hz`) to `G-6` (`1567.98 Hz`).
4. **Karplus-Strong Audio Engine (`synth.py`):** Runs in a **separate spawned process** (avoiding Python GIL contention from vision/GUI). Each pluck creates a fresh fractional-delay Karplus-Strong voice using vectorized NumPy slices—no per-sample Python loops and no prerecorded samples. Up to 12 voices are mixed, soft-clipped with `tanh`, and written to `sounddevice.OutputStream`.
5. **Real-Time Rendering (`renderer.py`):** The main thread draws the dark stage at up to 60 Hz, adding Gaussian string glow, 7 Hz transverse vibration animations, hand skeletons, note labels, and live telemetry.

### Architecture Diagram

```mermaid
flowchart TB
    subgraph MainProcess["Main Python Process"]
        Cam["📷 Camera Thread<br/>OpenCV VideoCapture + Flip"]
        Vis["🧠 Vision Thread<br/>MediaPipe VIDEO + Harp State Machine"]
        UI["🎨 Main Thread (HighGUI)<br/>Dark Canvas + Glow + 60 Hz Display"]
        Cam -->|"Latest Frame + Timestamp"| Vis
        Vis -->|"Immutable Scene Snapshot"| UI
        UI -->|"Undo / Clear Commands"| Vis
    end

    subgraph AudioProcess["Spawned Audio Process"]
        Q["Non-blocking Note Queue<br/>(Max 8 Batches, 120 ms TTL)"]
        Mix["🎼 NumPy Mixer<br/>12-Voice Fractional-Delay Karplus-Strong"]
        Out["🔊 sounddevice.OutputStream<br/>Blocking Float32 Writer"]
        Q --> Mix --> Out
    end

    Vis -->|"enqueue (note, velocity)"| Q
```

### 🎼 Musical Scale (24 Notes)

AirHarp maps string lengths (`0.14` to `1.10` image heights) to 24 notes using the pitch classes **C, D, Eb, G, Ab** (`65.41 Hz` to `1567.98 Hz`):

| Octave | C | D | Eb | G | Ab |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **2** | `C-2` (36) | `D-2` (38) | `Eb-2` (39) | `G-2` (43) | `Ab-2` (44) |
| **3** | `C-3` (48) | `D-3` (50) | `Eb-3` (51) | `G-3` (55) | `Ab-3` (56) |
| **4** | `C-4` (60) | `D-4` (62) | `Eb-4` (63) | `G-4` (67) | `Ab-4` (68) |
| **5** | `C-5` (72) | `D-5` (74) | `Eb-5` (75) | `G-5` (79) | `Ab-5` (80) |
| **6** | `C-6` (84) | `D-6` (86) | `Eb-6` (87) | `G-6` (91) | — |

<details>
<summary><strong>📐 Mathematical Details: Pinch, Crossing, Pitch & Karplus-Strong DSP</strong></summary>

- **Normalized Coordinates:** Landmark `(x, y)` is converted to `p = x * (W / H) + i * y`, keeping all distances in aspect-ratio-preserving image-height units.
- **Pinch Ratio:** `R = |p4 - p8| / max(|p5 - p17|, 0.04)`. Enters `PINCH` when `R <= 0.30` for `45 ms`; exits when `R >= 0.46` for `45 ms`.
- **Crossing Local Frame:** For wire `A -> B` of length `L`, a fingertip `p` is transformed via `z = (p - A) * conj((B - A) / L)`, where `Re(z)` is position along the string and `Im(z)` is signed perpendicular distance. Crossings require arming at `|d| >= 0.028`, passing through the `0.006` opposite deadband within `100 ms`, speed `>= 0.12` heights/s, and a `110 ms` wire cooldown.
- **Pitch Quantization:**
  ```text
  x = clamp((L - 0.14) / 0.96, 0, 1)
  k = floor(23 * (1 - x) + 0.5)
  m = 36 + 12 * floor(k / 5) + [0, 2, 3, 7, 8][k mod 5]
  f = 440 * 2^((m - 69) / 12) Hz
  ```
- **Why Karplus-Strong?** The Karplus-Strong algorithm models a vibrating string using a short noise burst fed into a delay line and low-pass averaging filter. It produces natural, organic plucked-string timbres with minimal CPU overhead and zero audio files.
- **Fractional-Delay DSP:** At sample rate `F` and frequency `f`, delay length is `N = floor(F / f - 0.5)` with fractional part `r = F / f - 0.5 - N`. Excitation noise is shaped in the frequency domain with a 4th-order roll-off (`fc = 850 + 8000 * v^2 Hz`) and fed into:
  ```text
  y[t] = (g / 2) * ((1 - r) * y[t - N] + y[t - N - 1] + r * y[t - N - 2])
  ```
  where `g = 10^(-3 / (f * T60))` and `T60 = 1.5 + 1.8 * v` seconds. Active voices are summed and soft-limited via `0.93 * tanh(0.72 * sum)`.

</details>

---

## 🧰 Technology Stack

| Technology | Version | Purpose |
| :--- | :---: | :--- |
| **Python** | `3.12` | Core runtime and standard library (`multiprocessing`, `threading`, `unittest`). |
| **MediaPipe** | `0.10.21` | `HandLandmarker` Tasks API in `VIDEO` mode for 21-landmark hand tracking. |
| **OpenCV** | `4.11.0.86` | Webcam capture, frame mirroring, HighGUI window, and 2D glow/wave rendering. |
| **NumPy** | `1.26.4` | Vectorized FFT excitation shaping, fractional-delay Karplus-Strong synthesis, and mixing. |
| **SoundDevice** | `0.5.2` | Low-level PortAudio bindings for blocking `float32` audio output. |
| **JAX / jaxlib** | `0.4.38` | Compatibility pins required by the MediaPipe runtime environment. |
| **Multiprocessing & Threading** | Built-in | Isolates audio synthesis in its own process and decouples capture, inference, and UI. |

---

## 📁 Project Structure

```text
AirHarp/
├── main.py             # CLI options, lifecycle management, smoke modes, and HighGUI window
├── tracker.py          # Camera capture thread, MediaPipe VIDEO graph, and hand association
├── strings.py          # Pure gesture state machine, crossing detector, and 24-note pitch mapper
├── synth.py            # Fractional-delay Karplus-Strong voices, mixer, and spawned audio process
├── renderer.py         # Dark canvas, string glow, 7 Hz vibration animation, and telemetry panel
├── model.py            # Official MediaPipe model downloader and SHA-256 integrity verifier
├── test_airharp.py     # Offline unittest suite for gestures, scale, rendering, and DSP pitch
├── requirements.txt    # Pinned binary wheel dependencies
├── README.md           # Project documentation
└── models/
    └── hand_landmarker.task  # Downloaded and SHA-256-verified MediaPipe model
```

---

## ⚙️ Configuration and Performance

AirHarp launches with a balanced default configuration (**`640 × 480`**, **`30 FPS`**, **`48000 Hz`**, **`256`** audio block size).

### Supported Command-Line Options

| Flag | Default | Choices / Type | Description |
| :--- | :---: | :---: | :--- |
| `--camera` | `0` | `int` | Webcam device index. |
| `--width` | `640` | `int` | Requested capture width in pixels. |
| `--height` | `480` | `int` | Requested capture height in pixels. |
| `--fps` | `30` | `int` | Requested camera frame rate. |
| `--device` | System default | `int` | Audio output device index (from `--devices`). |
| `--rate` | `48000` | `44100`, `48000` | Audio sample rate in Hz. |
| `--block` | `256` | `128`, `256`, `512`, `1024` | Audio frames per output block. |
| `--devices` | — | Flag | Print available audio devices and exit. |
| `--check-model` | — | Flag | Initialize the MediaPipe `VIDEO` graph on a blank frame and exit. |
| `--test-audio` | — | Flag | Play one synthesized `C-4` test pluck and exit. |

### Practical Configuration Examples

```powershell
# Default recommended launch
.\.venv\Scripts\python.exe main.py --camera 0 --width 640 --height 480 --fps 30 --rate 48000 --block 256

# Switch to an external USB webcam
.\.venv\Scripts\python.exe main.py --camera 1

# Lower resolution for older or battery-saving laptops
.\.venv\Scripts\python.exe main.py --width 480 --height 360 --fps 30

# List audio devices, then target a specific WASAPI or headphone output
.\.venv\Scripts\python.exe main.py --devices
.\.venv\Scripts\python.exe main.py --device 8 --rate 48000 --block 256

# Reduce audio crackling on busy systems (larger buffer)
.\.venv\Scripts\python.exe main.py --rate 44100 --block 512

# Lower audio buffer for tighter responsiveness (if system handles it cleanly)
.\.venv\Scripts\python.exe main.py --block 128
```

### Targets vs. Measured Behavior

- **Design Targets:** ~30 processed FPS at `640×480`, MediaPipe detector median near `11 ms`, and zero audio underruns/queue drops.
- **Real-World Factors:** Actual latency and FPS depend on CPU load, lighting, webcam exposure, and Windows audio driver buffering (for example, Windows MME default output can report higher driver latency than WASAPI, and webcam drivers may ignore requested FPS).

---

## 🧪 Testing and Verification

AirHarp includes an offline automated test suite (`test_airharp.py`) and built-in hardware smoke checks.

```powershell
# Run all 13 offline unit tests (gestures, scale, rendering, DSP pitch accuracy)
.\.venv\Scripts\python.exe -m unittest -v

# Verify MediaPipe VIDEO graph initialization on a blank frame
.\.venv\Scripts\python.exe main.py --check-model

# List available audio input/output devices
.\.venv\Scripts\python.exe main.py --devices

# Play a single C-4 test pluck (keep speaker volume low)
.\.venv\Scripts\python.exe main.py --test-audio
```

**Verified Results (Windows 11 x64, Python 3.12):**
- **Automated Unit Tests:** `13/13` passed in `1.059s`, with a maximum measured DSP pitch error of `0.045 cents` across all 24 notes at both `44100 Hz` and `48000 Hz`.
- **Model Verification:** `hand_landmarker.task` SHA-256 verified (`fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1`); `--check-model` returned `VIDEO graph OK, blank-frame hands 0`.
- **Audio & Live Launch:** `--test-audio` and full live webcam execution launched and exited cleanly on Windows 11 (`48000 Hz / 96.0 ms` on default Realtek MME output), confirmed with manual user testing.

---

## 🛠️ Troubleshooting

<details>
<summary><strong>🐍 Python is not recognized / Python 3.12 is missing</strong></summary>

- Install **Python 3.12 (64-bit)** from [python.org/downloads/windows](https://www.python.org/downloads/windows/).
- Verify with `py -3.12 --version`.
- If `py` is not found, ensure the Python Launcher was selected during installation or run Python directly using its full path.

</details>

<details>
<summary><strong>📦 Virtual environment problems, ModuleNotFoundError, or pip install failures</strong></summary>

- Always run commands using `.\.venv\Scripts\python.exe` so you use the project environment instead of system Python.
- Confirm 64-bit Python 3.12 is active (MediaPipe `0.10.21` wheels require 64-bit Python ≤ 3.12).
- If `.venv` is corrupted, delete it and recreate it:
  ```powershell
  Remove-Item -Recurse -Force .venv
  py -3.12 -m venv .venv
  .\.venv\Scripts\python.exe -m pip install --upgrade pip
  .\.venv\Scripts\python.exe -m pip install -r requirements.txt
  ```

</details>

<details>
<summary><strong>⬇️ Model download failure (model.py)</strong></summary>

- Check your internet connection and firewall/proxy settings; `model.py` downloads from `storage.googleapis.com` over HTTPS and enforces a strict SHA-256 check.
- Re-run `.\.venv\Scripts\python.exe model.py` to retry cleanly.

</details>

<details>
<summary><strong>📷 Camera not opening or webcam permission denied</strong></summary>

- Open **Windows Settings → Privacy & security → Camera** and enable **Camera access** and **Let desktop apps access your camera**.
- Close other apps that may be using the webcam (Zoom, Teams, Discord, Camera app, browser tabs).
- Try another camera index:
  ```powershell
  .\.venv\Scripts\python.exe main.py --camera 1
  ```

</details>

<details>
<summary><strong>🖐️ Hand detection not working, poor tracking in low light, or strings not appearing</strong></summary>

- Face a diffuse light source (avoid sitting with a bright window directly behind you) and keep palms facing the camera.
- Ensure **both** hands are clearly visible and pinch thumb + index together firmly until `DRAWING` appears.
- Strings shorter than 14% of the frame height are intentionally discarded—stretch your hands further apart before releasing.

</details>

<details>
<summary><strong>🔊 No sound output, incorrect audio device, audio delay, or crackling</strong></summary>

- Test audio in isolation first:
  ```powershell
  .\.venv\Scripts\python.exe main.py --devices
  .\.venv\Scripts\python.exe main.py --test-audio
  ```
- Select a specific output device from `--devices` (for example, a WASAPI device for lower latency):
  ```powershell
  .\.venv\Scripts\python.exe main.py --device 8
  ```
- If you hear crackling or underruns, increase the block size or switch to `44100 Hz`:
  ```powershell
  .\.venv\Scripts\python.exe main.py --rate 44100 --block 512
  ```

</details>

<details>
<summary><strong>📉 Low FPS or application closing unexpectedly</strong></summary>

- Press `V` inside AirHarp to hide the background webcam video while keeping hand tracking active.
- Lower the capture resolution:
  ```powershell
  .\.venv\Scripts\python.exe main.py --width 480 --height 360
  ```
- If the app closes unexpectedly, run it from PowerShell (not by double-clicking) so you can read the full traceback.

</details>

---

## 🔒 Privacy and Offline Support

- **Local Processing:** All webcam capture, MediaPipe landmark inference, gesture detection, and audio synthesis execute locally on your PC.
- **No Cloud or Telemetry:** No camera frames are saved to disk or uploaded to any server.
- **No Accounts or API Keys:** No sign-in, paid APIs, or subscriptions are used.
- **Offline Ready:** Internet access is only needed once during initial setup to install Python wheels and download `hand_landmarker.task`. After that, AirHarp runs completely offline.

---

## 🤝 Development & AI Assistance

AirHarp started as a personal project to explore how computer vision and real-time audio synthesis could come together to create an interactive musical experience.

I defined the project's vision, interaction design, and feature requirements, guided the development process, reviewed the implementation, and tested the application directly on my own hardware.

Throughout development, I used **Google Gemini**, **Google Antigravity**, **OpenAI ChatGPT**, **OpenAI Codex**, and **Astra 6.3** to assist with technical research, architecture, code generation, mathematical implementation, and debugging.

This project reflects my experience combining creative ideas, hands-on experimentation, and modern AI-assisted development workflows.

---

## 🗺️ Future Roadmap

Potential future enhancements under consideration (not yet implemented):

- [ ] Improved audio latency (direct WASAPI / exclusive-mode tuning)
- [ ] Additional musical scales and tuning presets
- [ ] Custom instrument timbres and synthesis parameters
- [ ] Gesture-based volume and sustain controls
- [ ] MIDI output support for external DAWs
- [ ] Session recording and playback
- [ ] Customizable visual themes
- [ ] Enhanced string and particle animations
- [ ] Standalone Windows executable (`.exe`) packaging

---

<a id="-developer"></a>
<div align="center">

## 👨‍💻 Developer

### **Faizan Ali**
*Python Developer | MCA Student | AI Automation Enthusiast*

<p>
  <a href="https://github.com/FaiizanAly">
    <img src="https://img.shields.io/badge/GitHub-FaiizanAly-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub" />
  </a>
  <a href="https://linkedin.com/in/faiizanaly/">
    <img src="https://img.shields.io/badge/LinkedIn-faiizanaly-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn" />
  </a>
  <a href="https://dev-faizan.vercel.app/">
    <img src="https://img.shields.io/badge/Portfolio-dev--faizan-06B6D4?style=for-the-badge&logo=vercel&logoColor=white" alt="Portfolio" />
  </a>
  <a href="https://www.instagram.com/faiizanaly/">
    <img src="https://img.shields.io/badge/Instagram-faiizanaly-E4405F?style=for-the-badge&logo=instagram&logoColor=white" alt="Instagram" />
  </a>
  <a href="mailto:git.faizanali@gmail.com">
    <img src="https://img.shields.io/badge/Email-git.faizanali%40gmail.com-69F5BA?style=for-the-badge&logo=gmail&logoColor=150F0E&labelColor=150F0E" alt="Email" />
  </a>
</p>

<br />

**Designed & Developed with ❤️ by Faizan Ali**

Made in India 🇮🇳

⭐ *If you enjoyed AirHarp, consider giving this repository a star!*

[⬆️ Back to Top](#top)

</div>
