package seedbank;

import java.io.PrintStream;
import java.util.List;

/** The command line of the seed bank, without the parts that need a real process. */
public class App {
    static final int OK = 0;
    static final int USAGE_ERROR = 2;

    private static final String USAGE =
            """
            Usage: seedbank <command>

              list                         one line per accession
              label CODE                   the packet label of one accession
              export [--status STATUS] [--format FORMAT] [--out FILE]
                                           the accessions as CSV or for the warehouse

            STATUS is available or exhausted. FORMAT is csv (the default) or pgcopy.
            """;

    private final Catalogue catalogue;

    public App(Catalogue catalogue) {
        this.catalogue = catalogue;
    }

    /** Runs one command and returns the exit code. */
    public int run(List<String> arguments, PrintStream out, PrintStream err) {
        try {
            if (arguments.isEmpty()) {
                throw new UsageException("No command given");
            }
            List<String> options = arguments.subList(1, arguments.size());
            switch (arguments.get(0)) {
                case "list" -> list(options, out);
                case "label" -> label(options, out);
                case "export" -> new ExportCommand(catalogue).run(options, out);
                default -> throw new UsageException("Unknown command: " + arguments.get(0));
            }
            return OK;
        } catch (UsageException e) {
            err.println(e.getMessage());
            err.print(USAGE);
            return USAGE_ERROR;
        }
    }

    private void list(List<String> options, PrintStream out) {
        if (!options.isEmpty()) {
            throw new UsageException("list takes no options");
        }
        for (Accession accession : catalogue.all()) {
            out.print(accession.code() + "  " + accession.species() + "  " + accession.seeds() + "\n");
        }
    }

    private void label(List<String> options, PrintStream out) {
        if (options.size() != 1) {
            throw new UsageException("label needs one accession code");
        }
        String code = options.get(0);
        Accession accession =
                catalogue.find(code).orElseThrow(() -> new UsageException("Unknown accession: " + code));
        out.print(new PacketLabel().print(accession));
    }
}
