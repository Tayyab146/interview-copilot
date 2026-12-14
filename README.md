# Interview Copilot • Windows MVP

Install 64-bit Python 3.12 or 3.13 with Tk and the Python launcher on Windows 10/11. Extract the ZIP and double-click start.cmd. It installs dependencies into .venv. The launcher tries python on PATH first, then py -3.13 and py -3.12.

Local mode is selected by default. Install Ollama for Windows, open it and run `ollama pull qwen2.5:3b` in Command Prompt. Type a question and press Enter. First use of Start listening downloads Faster-Whisper base.en. Local mode uses CPU transcription and the loopback Ollama server. No OpenAI credentials are needed. Switching modes clears the session.

For cloud mode uncheck Local. Enter a billed OpenAI API key in the masked field or set OPENAI_API_KEY locally. Never commit keys. Paste relevant resume and job facts. Type "Why did NCCL fall back to TCP?" and press Enter. Select Short, Deep or Commands to regenerate. Reset between candidates. Close to clear the key.

## Audio check

Use only for practice or explicitly permitted interviews. Get everyone's permission for voice matching, transcription and AI assistance. Close other playback apps. The selector uses Windows default devices.

* Teams / playback (default) captures all system playback. Select this if you hear both people through the same output. Match the Teams speaker device to the Windows default.
* Microphone only captures both people from one mic.
* Combined processes playback and mic separately against one voice profile. Use headphones to reduce duplicate audio.
* Separate sources skips voice matching and assigns playback to interviewer and microphone to candidate.

For shared audio, press Start listening and wait for the candidate prompt. First use downloads the Sherpa-ONNX CAMPPlus model. Have only the candidate speak continuously for 6–10 seconds through the selected device, then pause for one second. The first clip with at least three seconds of active audio becomes the candidate reference. Enrollment attempts stay local. Wait for Voice ready before beginning. Stop and restart to enroll again if the wrong person spoke. The reference stays in memory for this listening session. Reset before changing candidates.

Test one candidate answer and one interviewer question separately. Only interviewer turns trigger automatic suggestions. Type missed questions in Ask. This experimental two-person matcher compares each pause-delimited clip to the candidate. A low similarity score assumes the other person is the interviewer. Very short, ambiguous or inconsistent clips are labeled Unknown. Overlap, noisy audio, background speakers and device changes can cause wrong labels. It cannot separate simultaneous voices. Stop cancels display updates but cannot recall requests already sent.

In cloud mode the app sends English speech clips to OpenAI and includes profile text and up to 24 recent turns in answer requests. No local recording or transcript files. The overlay may appear in screen shares. Fixed energy thresholds and 700 ms silence split speech, with a 25 second cap. Quiet speech may be missed, long turns split, or background sounds transcribed. Remote statements can trigger answers. Suggestions may contain mistakes.

## Development

Run python -m unittest -v under Python 3.12 or 3.13. For an optional Windows executable run .venv\\Scripts\\python -m pip install pyinstaller then .venv\\Scripts\\pyinstaller --onefile --windowed --collect-all pyaudiowpatch --name InterviewCopilot app.py. Test dist/InterviewCopilot.exe before distributing.
