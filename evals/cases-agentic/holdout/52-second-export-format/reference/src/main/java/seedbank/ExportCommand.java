package seedbank;

import java.io.IOException;
import java.io.PrintStream;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Iterator;
import java.util.List;

/** {@code export}: writes the accessions to standard output or into a file. */
class ExportCommand {
    private static final String CSV = "csv";
    private static final String PG_COPY = "pgcopy";

    private final Catalogue catalogue;

    ExportCommand(Catalogue catalogue) {
        this.catalogue = catalogue;
    }

    void run(List<String> options, PrintStream out) {
        List<Accession> accessions = catalogue.all();
        String format = CSV;
        Path file = null;
        Iterator<String> remaining = options.iterator();
        while (remaining.hasNext()) {
            String option = remaining.next();
            switch (option) {
                case "--status" -> accessions = catalogue.withStatus(status(valueOf(option, remaining)));
                case "--format" -> format = valueOf(option, remaining);
                case "--out" -> file = Path.of(valueOf(option, remaining));
                default -> throw new UsageException("Unknown option: " + option);
            }
        }

        String export = render(accessions, format);
        if (file == null) {
            out.print(export);
        } else {
            save(export, file);
        }
    }

    private static String render(List<Accession> accessions, String format) {
        return switch (format) {
            case CSV -> new CsvWriter().write(new AccessionTable(accessions));
            case PG_COPY -> new PgCopyWriter().write(accessions);
            default -> throw new UsageException("Unknown format: " + format);
        };
    }

    private static String valueOf(String option, Iterator<String> remaining) {
        if (!remaining.hasNext()) {
            throw new UsageException(option + " needs a value");
        }
        return remaining.next();
    }

    private static Status status(String label) {
        return Status.fromLabel(label)
                .filter(status -> status != Status.WITHDRAWN)
                .orElseThrow(() -> new UsageException("Unknown status: " + label));
    }

    private static void save(String export, Path file) {
        try {
            Files.writeString(file, export);
        } catch (IOException e) {
            throw new UncheckedIOException("Cannot write " + file, e);
        }
    }
}
