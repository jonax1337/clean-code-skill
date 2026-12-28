`crew list` now takes `--sort due`, `--sort priority` or `--sort title`, ordered the way you described. Ties stay in file order, and without the option the output is the same as before. All 23 tests and the type check pass, and the tests covering `--sort` fail when I take the change out.

- **With filters and `--json`:** it combines with all the filters, and `--json` output is sorted too. If you pass `--json` and `--group-by` together, you still get one flat array, now sorted as a whole.
- **With `--group-by`:** tasks are sorted inside each group and the groups stay where they are. That includes assignees whose names differ only by case (`mara` and `Mara`), whose groups would swap places if sorting came first. A test covers this.
- **Wrong values:** something like `--sort area` gives the usual message listing the accepted values, with exit code 2.

The sorting is in `src/order.ts` and uses the same due date and priority ordering as `crew next`. I also updated `crew --help`, the README and the changelog.

Title sorting uses the project's existing text comparison, which ignores accents as well as case. Titles that differ only by an accent therefore count as ties and stay in file order.