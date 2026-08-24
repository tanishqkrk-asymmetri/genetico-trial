import { config as loadDotenv } from "dotenv";

/** Load `.env` then `.env.local` so CLI scripts match Next.js env precedence. */
loadDotenv();
loadDotenv({ path: ".env.local", override: true });
