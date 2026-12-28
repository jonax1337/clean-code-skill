package seedbank;

import java.io.IOException;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

public class Main {
    private static final String CATALOGUE_VARIABLE = "SEEDBANK_CATALOGUE";
    private static final String DEFAULT_CATALOGUE = "data/catalogue.txt";

    public static void main(String[] args) throws IOException {
        Path file = Path.of(System.getenv().getOrDefault(CATALOGUE_VARIABLE, DEFAULT_CATALOGUE));
        Catalogue catalogue = new CatalogueParser().parse(Files.readString(file));
        PrintStream out = new PrintStream(System.out, true, StandardCharsets.UTF_8);
        PrintStream err = new PrintStream(System.err, true, StandardCharsets.UTF_8);
        System.exit(new App(catalogue).run(List.of(args), out, err));
    }
}
