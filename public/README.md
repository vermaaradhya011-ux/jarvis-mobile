# J.A.R.V.I.S. v5.0 + SLCP

SLCP is the mathematics workspace built into JARVIS. It includes:
- Statistics: count, sum, mean, median, mode, range, population and sample standard deviation
- Linear equations: solve `ax + b = c` and graph `y = mx + k`
- Calculus: polynomial derivatives and definite integrals
- Probability: equally likely outcomes, fraction, decimal, percentage and complement
- Five short practice questions with explanations
- Learning-level selector: foundations, school, senior secondary, college and advanced

## Project structure
- `server.js` — Express backend and private AI API connection
- `public/index.html` — JARVIS dashboard and SLCP module
- `.env.example` — placeholder configuration only

## Run
Requires Node.js 18+.
1. `npm install`
2. Copy `.env.example` to `.env`
3. Add your private API key and an available model to `.env`
4. `npm start`
5. Open `http://localhost:3000`

For hosted deployment, set the start command to `npm start`, use the repository root as the service root, and configure `OPENAI_API_KEY` and `OPENAI_MODEL` as private environment variables in the hosting dashboard.

**Security:** Never upload `.env` or put an API key in browser code, GitHub, screenshots, or messages. Ask a parent or guardian before enabling paid API usage.

## SLCP scope
This is a learning calculator, not a full computer algebra system. The calculus panel supports polynomial expressions with whole-number powers up to 20. The probability calculator assumes equally likely outcomes. Verify important academic work and use the lesson level appropriate to your course.

## Privacy and limitations
JARVIS stores tasks, notes, reminders, preferences and recent chat in browser local storage. Reminders only alert while the page is open. The webpage cannot control Android settings or run background actions. If AI is enabled, chat messages are sent to your configured server and AI provider.
