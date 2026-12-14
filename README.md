# Interview Copilot • Windows MVP

Install 64-bit Python 3.12 or 3.13 with Tk and the Python launcher on Windows 10/11. Extract the ZIP and double-click start.cmd. It installs dependencies into .venv. The launcher tries python on PATH first, then py -3.13 and py -3.12.

Local mode is selected by default. Install Ollama for Windows, open it and run `ollama pull qwen2.5:3b` in Command Prompt. Type a question and press Enter. First use of Start listening downloads Faster-Whisper base.en. Local mode uses CPU transcription and the loopback Ollama server. No OpenAI credentials are needed. Switching modes clears the session.

For cloud mode uncheck Local. Enter a billed OpenAI API key in the masked field or set OPENAI_API_KEY locally. Never commit keys. Paste relevant resume and job facts. Type "Why did NCCL fall back to TCP?" and press Enter. Select Short, Deep or Commands to regenerate. Reset between candidates. Close to clear the key.

## Audio check

Use only for practice or explicitly permitted interviews. Obtain everyone's permission. Close other playback apps. Set Windows default output and meeting output to the same stereo headset and default recording device to its microphone. Confirm consent and start listening. Play a spoken question on the headset, pause, then answer aloud. Check that both labels appear and only remote speech generates suggestions. Stop before switching devices. Stop cancels display updates, but cannot recall requests already sent. Reset clears displayed session content and candidate facts.

In cloud mode the app sends English speech clips to OpenAI and includes profile text and up to 24 recent turns in answer requests. No local recording or transcript files. The overlay may appear in screen shares. All playback including notifications is treated as remote. Fixed energy thresholds and 700 ms silence split speech, with a 25 second cap. Quiet speech may be missed, long turns split, or background sounds transcribed. Remote statements can trigger answers. No voice identification within a mixed channel. Suggestions may contain mistakes.

## Development

Run python -m unittest -v under Python 3.12 or 3.13. For an optional Windows executable run .venv\\Scripts\\python -m pip install pyinstaller then .venv\\Scripts\\pyinstaller --onefile --windowed --collect-all pyaudiowpatch --name InterviewCopilot app.py. Test dist/InterviewCopilot.exe before distributing.
