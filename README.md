# J.A.R.V.I.S. v5.0 — Smart Assistant

A mobile-friendly personal assistant dashboard with AI chat (optional), voice input/output where supported, tasks, notes, reminders, routines, a focus timer, backup/restore, and an installable offline app shell.

## Run on a computer

Requires Node.js 18 or newer.

1. Extract the ZIP and open a terminal in the `JARVIS_v5` folder.
2. Run `npm install`.
3. Copy `.env.example` to `.env`.
4. Add your private API key and a model available to your API project:

   ```env
   OPENAI_API_KEY=your_private_key_here
   OPENAI_MODEL=your_available_model_name
   PORT=3000
   ```

5. Run `npm start`.
6. Open `http://localhost:3000`.

AI is optional: without the API settings, the local tools still work. API usage may cost money; ask a parent or guardian before enabling paid API access.

## Use on Android

The server must run on a computer or hosting service that your phone can reach. Open that server's HTTPS address in Chrome. For local network testing, both devices need to be on the same Wi-Fi and you can use the computer's local IP with port 3000. Do not expose the server publicly without appropriate hosting security. Install may appear in Chrome's menu when served over HTTPS (or localhost).

## v5.0 updates

- Fixed the project layout: the web app now lives in `public/`, matching the Express static server.
- Migrates existing v4 browser data into v5 storage keys the first time it loads; v4 data is left intact.
- Export and import JSON backups for tasks, notes, reminders and preferences.
- Browser notification permission option for reminders, with an alert fallback.
- PWA manifest, app icon and service worker for caching the app shell offline.
- Server response hardening, request-size limit, input validation and a simple per-IP chat rate limit.

## Important limits and privacy

- AI chat sends the recent conversation to your server and configured AI provider. Keep the API key in the server `.env` only; never place it in browser code, GitHub, screenshots or messages.
- Reminders are checked while the page is open. Browser notifications do not turn this into a guaranteed Android background alarm service.
- The webpage cannot control Android settings, read private phone data, or silently perform device actions.
- Tasks, notes, reminders, preferences and recent chat are stored in browser local storage on that device. Do not save passwords, OTPs, payment details or sensitive personal information.
- Offline caching covers the app shell, not AI chat or every external service.
