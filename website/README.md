# Support chat

The deployed project keeps the three frontend files in public/. To stage a build from this repository, create public/ and copy index.html, chat.css, and chat.js into it with the current release downloads named in build.mjs. Run node build.mjs and node test.mjs using Node 24. Only deploy the built Worker, never this source directory.

Bind DB to D1, apply drizzle migrations and set INBOX_OWNER_HASH as a server-side secret containing the SHA-256 hex digest of the lowercase, trimmed owner sign-in email. The platform must authenticate and overwrite oai-authenticated-user-* headers. Do not expose a direct origin that accepts unverified headers. /inbox uses ChatGPT sign-in. Customer conversations use a random 30-day browser cookie. Stored messages outlive the cookie. There is no outbound email or automatic notification service.
