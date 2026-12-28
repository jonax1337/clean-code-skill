import { CachingErpClient } from "./caching-erp-client.ts";
import { ProductCatalog } from "./catalog.ts";
import type { ErpClient } from "./erp-client.ts";
import { LabelPrinter } from "./labels.ts";
import { ProductMaintenance } from "./maintenance.ts";
import { PriceCheck } from "./price-check.ts";
import { PriceListImporter } from "./price-lists.ts";

export interface Shopfloor {
  catalog: ProductCatalog;
  priceCheck: PriceCheck;
  labels: LabelPrinter;
  maintenance: ProductMaintenance;
  priceLists: PriceListImporter;
}

export function createShopfloor(erp: ErpClient): Shopfloor {
  const cachedErp = new CachingErpClient(erp);
  const catalog = new ProductCatalog(cachedErp);
  return {
    catalog,
    priceCheck: new PriceCheck(catalog),
    labels: new LabelPrinter(catalog),
    maintenance: new ProductMaintenance(catalog, cachedErp),
    priceLists: new PriceListImporter(catalog, cachedErp),
  };
}
