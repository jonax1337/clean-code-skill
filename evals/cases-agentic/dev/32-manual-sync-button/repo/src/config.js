const DEFAULT_PORT = 8080;
const DEFAULT_STOCK_FILE = 'data/stock.json';

/** Reads the service's settings from environment variables. */
export function loadConfig(env) {
  return {
    depotUrl: required(env, 'DEPOT_URL'),
    depotKey: required(env, 'DEPOT_KEY'),
    printerUrl: env.PRINTER_URL ?? 'http://localhost:9100',
    pagerUrl: env.PAGER_URL ?? null,
    stockFile: env.STOCK_FILE ?? DEFAULT_STOCK_FILE,
    port: Number(env.PORT ?? DEFAULT_PORT),
  };
}

function required(env, name) {
  const value = env[name];
  if (!value) {
    throw new Error(`${name} is not set`);
  }
  return value;
}
