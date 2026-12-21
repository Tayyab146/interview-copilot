# Interview Copilot for macOS and Windows

## Project layout

| Location | Contents |
| --- | --- |
| [desktop/](desktop/) | Overlay, AI responses, audio capture, voice matching and Python setup |
| [tests/](tests/) | Desktop regression tests |
| [windows/](windows/README.md) | Windows installer sources and build instructions |
| [website/](website/README.md) | Download site, support inbox, database migrations and web tests |
| [.github/workflows/](.github/workflows/) | Windows build automation |

Run `start.cmd` on Windows or `bash start.command` on macOS from the extracted project. Keep the folders together. Both launchers use the root `requirements.txt`.

## Python version selection

Keep your current Python. Both launchers prefer an existing Python 3.12 or 3.13 with Tk. With a newer default such as 3.15 they use uv to download an isolated Python 3.13 runtime. First setup requires internet and either uv or pip. The runtime is cached by uv and the project uses its own virtual environment. Your default Python stays unchanged. Run the launcher instead of running desktop/app.py directly. If the download fails, install 64-bit Python 3.13 from python.org alongside your current version and relaunch.

## macOS quick start

This is a Python desktop app. There is no signed installer. If you have no Python, install [Python 3.12 or 3.13 with Tk](https://www.python.org/downloads/macos/) from python.org. If model downloads report certificate errors, run Install Certificates.command in the corresponding Python folder under Applications.

1. Extract the GitHub ZIP. In Terminal type `cd `, drag the extracted folder into Terminal and press Return.
2. Run `bash start.command`. This creates .venv-mac and installs dependencies on first launch. You can also double-click start.command in Finder if macOS permits it.
3. Choose Local or cloud as described below. Try a typed question first.
4. For microphone only, select the physical mic in System Settings → Sound → Input. Allow microphone access for Terminal or the application that launches Python when prompted. Check Privacy & Security → Microphone if needed. Restart the launcher after permission changes.

### Teams, Slack and other playback on Mac

To capture playback, install [BlackHole 2ch](https://existential.audio/blackhole/). Open Audio MIDI Setup and use + → Create Multi-Output Device. Select your stereo headphones or built-in output as primary and include BlackHole 2ch. Match sample rates and enable drift correction on the secondary device. [Detailed routing guide](https://github.com/ExistentialAudio/BlackHole/wiki/Multi-Output-Device).

Choose the Multi-Output Device as the call speaker or use it as the Mac output with the call set to system default. Keep the call microphone physical. The app reads BlackHole directly. Audio routed to this output from other apps can also be captured. Restore your usual output after the session.

Use Separate sources for a local candidate with a remote interviewer. Use Teams / playback when both voices come through the call. For shared modes follow the enrollment instructions below. Test with a permitted practice call before relying on the labels. No Mac hardware tests have been performed in this build.

## Windows quick start

If you have no Python, install 64-bit Python 3.12 or 3.13 with Tk and the Python launcher on Windows 10/11. Extract the ZIP and double-click start.cmd. It installs dependencies into .venv. The launcher tries python on PATH first, then py -3.13 and py -3.12.

## AI setup on both platforms

Local mode is selected by default. Install [Ollama](https://ollama.com/download) for your platform, open it and run `ollama pull qwen2.5:3b` in Terminal or Command Prompt. Type a question and press Enter. First use of Start listening downloads Faster-Whisper base.en. Local mode uses CPU transcription and the loopback Ollama server. No OpenAI credentials are needed. Switching modes clears the session.

For cloud mode uncheck Local. Enter a billed OpenAI API key in the masked field or set OPENAI_API_KEY locally. Never commit keys. Paste relevant resume and job facts. Type "Why did NCCL fall back to TCP?" and press Enter. Select Short, Deep or Commands to regenerate. Reset between candidates. Close to clear the key.

## Audio check

Use only for practice or explicitly permitted interviews. Get everyone's permission for voice matching, transcription and AI assistance. Close other playback apps. Windows uses the default devices. Mac playback uses BlackHole 2ch.

* Teams / playback (Windows default) captures all system playback. Select this if you hear both people through the same output. Match the Teams speaker device to the Windows default.
* Microphone only (Mac default) captures both people from one mic.
* Combined processes playback and mic separately against one voice profile. Use headphones to reduce duplicate audio.
* Separate sources skips voice matching and assigns playback to interviewer and microphone to candidate.

For shared audio, press Start listening and wait for the candidate prompt. First use downloads the Sherpa-ONNX CAMPPlus model. Have only the candidate speak continuously for 6–10 seconds through the selected device, then pause for one second. The first clip with at least three seconds of active audio becomes the candidate reference. Enrollment attempts stay local. Wait for Voice ready before beginning. Stop and restart to enroll again if the wrong person spoke. The reference stays in memory for this listening session. Reset before changing candidates.

Test one candidate answer and one interviewer question separately. Only interviewer turns trigger automatic suggestions. Type missed questions in Ask. This experimental two-person matcher compares each pause-delimited clip to the candidate. A low similarity score assumes the other person is the interviewer. For WhatsApp calls with both people on the same output, choose Teams / playback. After enrollment, only confident candidate matches are labeled Candidate on playback. All other playback speech goes to Interviewer, including short, ambiguous and mixed clips. This also applies to the playback side of Combined. Brief candidate replies and unrelated playback may therefore trigger suggestions. Uncertain microphone clips remain Unknown. Overlap, noisy audio, background speakers and device changes can cause wrong labels. It cannot separate simultaneous voices. Stop cancels display updates but cannot recall requests already sent.

In cloud mode the app sends English speech clips to OpenAI and includes profile text and up to 24 recent turns in answer requests. No local recording or transcript files. The overlay may appear in screen shares. Fixed energy thresholds and 700 ms silence split speech, with a 25 second cap. Quiet speech may be missed, long turns split, or background sounds transcribed. Remote statements can trigger answers. Suggestions may contain mistakes.

## Development

Run python -m unittest -v under Python 3.12 or 3.13. For an optional Windows executable run .venv\\Scripts\\python -m pip install pyinstaller then .venv\\Scripts\\pyinstaller --onefile --windowed --collect-all pyaudiowpatch --name InterviewCopilot desktop/app.py. Test dist/InterviewCopilot.exe before distributing.
