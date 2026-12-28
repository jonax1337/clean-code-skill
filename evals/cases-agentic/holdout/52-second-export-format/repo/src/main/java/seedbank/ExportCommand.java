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
    private final Catalogue catalogue;

    ExportCommand(Catalogue catalogue) {
        this.catalogue = catalogue;
    }

    void run(List<String> options, PrintStream out) {
        List<Accession> accessions = catalogue.all();
        Path file = null;
        Iterator<String> remaining = options.iterator();
        while (remaining.hasNext()) {
            String option = remaining.next();
            switch (option) {
                case "--status" -> accessions = catalogue.withStatus(status(valueOf(option, remaining)));
                case "--out" -> file = Path.of(valueOf(option, remaining));
                default -> throw new UsageException("Unknown option: " + option);
            }
        }

        String export = new CsvWriter().write(new AccessionTable(accessions));
        if (file == null) {
            out.print(export);
        } else {
            save(export, file);
        }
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
