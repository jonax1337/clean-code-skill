I rewrote `shipping_fee` and `delivery_days` so they read top to bottom, and the results are unchanged. I ran the old and new versions side by side on about 327,000 comparisons, covering zones, services, membership, weights and order values around each limit, bulky items and lead times. Every fee, delivery window and error message matched. All 72 tests pass, and the office command runs on the sample orders.

**What's different in `tendril/shipping.py`**
- **Prices and delivery days:** these now sit in small tables at the top of the file, by zone, much like the README table.
- **`shipping_fee`:** it now reads as a short sequence. An empty order costs nothing, an unknown service is an error, and over 30 kg goes by freight. Otherwise it's the standard or express fee plus the bulky surcharge.
- **Helper functions:** the standard fee, free shipping, express fee and bulky surcharge each have their own short function, so you can look up just the part a customer asks about.
- **`delivery_days`:** it starts from the zone's normal window, applies the bulky, heavy and member adjustments, then adds the production time.

**Easy to trip over when explaining a fee** (all unchanged)
- A parcel of exactly 2 kg or 10 kg gets the lower fee on standard but the higher one on express.
- Free shipping starts at exactly 75.00 (40.00 for members), but abroad the goods must be *above* 150.00.
- The member discount on express doesn't apply to the bulky surcharge.
- Members' standard delivery window ends a day sooner, but only if everything is in stock. The README doesn't mention this.

I also added tests for these rules and limits, since only a few were covered before. They passed on your original code before I changed anything. Nothing is committed yet.