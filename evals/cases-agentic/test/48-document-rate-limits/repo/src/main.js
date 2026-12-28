import { readFileSync } from "node:fs";
import { createAccountDirectory } from "./accounts.js";
import { createApp } from "./app.js";
import { createEngineClient } from "./engine.js";
import { createServer } from "./server.js";

const port = Number(process.env.PORT ?? 8080);
const accounts = JSON.parse(readFileSync(process.env.ACCOUNTS_FILE ?? "data/accounts.json", "utf8"));

const app = createApp({
  accounts: createAccountDirectory(accounts),
  engine: createEngineClient(process.env.ENGINE_URL ?? "http://localhost:9090"),
});

createServer(app).listen(port, () => {
  console.log(`tolkhub listens on port ${port}`);
});
