# Windows beta build

From the repository root on Linux x86-64 with GCC, GNU binutils (including i386pep) and Python 3, run `python windows/build.py`. The script generates an unsigned per-user online installer in windows/InterviewCopilotSetup.exe. It embeds the listed runtime sources and uses Windows Package Manager for missing Python and pip for dependencies. Source is accessible to recipients. Do not include credentials.

Copy the installer next to website/public/index.html and update the SHA-256 on the page after each build. Verify the prompt, cancellation, fresh install, existing Python path, Start shortcut and both AI modes on a Windows x64 machine before promoting beyond beta. Remove the Start menu shortcut and the Interview Copilot directory under LocalAppData to uninstall. Model caches and Python are shared.

The Windows workflow builds an alternative Inno Setup package with an uninstaller. It has a different installation path and hash. Do not substitute that binary without updating the page.
