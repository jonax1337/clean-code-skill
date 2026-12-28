import { startApp } from "./hidden_support.js";

const { get } = startApp();
process.stdout.write((await get("/v1/help")).body);
