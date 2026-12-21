# Support chat

The public page, stylesheet and chat widget live in `public/`. Server routes and access checks live in `worker.mjs`. Schema migrations live in `drizzle/`.

From `website/`, stage the current Windows release files in `public/` as `InterviewCopilotSetup-0.2.1.exe` and `InterviewCopilot-0.2.1.zip`. For compatibility, also copy the installer to `InterviewCopilotSetup.exe`. Generated downloads are ignored by Git. Run `node build.mjs` and `node test.mjs` with Node 24. Only deploy the built Worker, never this source directory.

Bind DB to D1, apply drizzle migrations and set INBOX_OWNER_HASH as a server-side secret containing the SHA-256 hex digest of the lowercase, trimmed owner sign-in email. The platform must authenticate and overwrite oai-authenticated-user-* headers. Do not expose a direct origin that accepts unverified headers. /inbox uses ChatGPT sign-in. Customer conversations use a random 30-day browser cookie. Stored messages outlive the cookie. There is no outbound email or automatic notification service.
