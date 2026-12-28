import { createApp } from './app.js';
import { loadConfig } from './config.js';
import { DepotClient } from './depot-client.js';
import { FileStorage } from './file-storage.js';
import { LabelPrinter } from './label-printer.js';
import { Pager } from './pager.js';
import { createHttpServer } from './server.js';

const config = loadConfig(process.env);
const logger = console;

const app = createApp({
  depot: new DepotClient({ baseUrl: config.depotUrl, key: config.depotKey }),
  printer: new LabelPrinter({ url: config.printerUrl }),
  pager: new Pager({ url: config.pagerUrl, logger }),
  storage: new FileStorage(config.stockFile),
  logger,
});
const server = createHttpServer(app);

await app.start();
server.listen(config.port, () => logger.info(`listening on port ${config.port}`));

for (const signal of ['SIGINT', 'SIGTERM']) {
  process.once(signal, async () => {
    server.close();
    await app.close();
  });
}
