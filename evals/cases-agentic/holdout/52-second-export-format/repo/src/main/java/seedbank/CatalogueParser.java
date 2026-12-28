package seedbank;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Function;

/** Reads the catalogue file; the README describes its format. */
public class CatalogueParser {
    private static final Set<String> FIELDS = Set.of(
            "species", "common name", "collected", "locality", "altitude", "germination", "seeds", "status", "notes");

    public Catalogue parse(String text) {
        List<Accession> accessions = new ArrayList<>();
        String code = null;
        Map<String, String> fields = new HashMap<>();
        for (String line : text.lines().map(String::strip).filter(line -> !line.isEmpty()).toList()) {
            if (line.startsWith("[") && line.endsWith("]")) {
                if (code != null) {
                    accessions.add(accession(code, fields));
                }
                code = line.substring(1, line.length() - 1);
                fields.clear();
            } else {
                addField(code, fields, line);
            }
        }
        if (code != null) {
            accessions.add(accession(code, fields));
        }
        return new Catalogue(accessions);
    }

    private static void addField(String code, Map<String, String> fields, String line) {
        int equals = line.indexOf('=');
        String name = equals < 0 ? line : line.substring(0, equals).strip();
        if (code == null || equals < 0 || !FIELDS.contains(name)) {
            throw new CatalogueException("Unexpected line in the catalogue: " + line);
        }
        fields.put(name, line.substring(equals + 1).strip());
    }

    private static Accession accession(String code, Map<String, String> fields) {
        for (String required : List.of("species", "seeds", "status")) {
            if (!fields.containsKey(required)) {
                throw new CatalogueException(code + " has no " + required);
            }
        }
        return new Accession(
                code,
                text(fields, "species"),
                text(fields, "common name"),
                value(code, fields, "collected", LocalDate::parse),
                text(fields, "locality"),
                value(code, fields, "altitude", Integer::valueOf),
                value(code, fields, "germination", BigDecimal::new),
                value(code, fields, "seeds", Integer::valueOf),
                value(code, fields, "status", label -> Status.fromLabel(label).orElseThrow(IllegalArgumentException::new)),
                text(fields, "notes"));
    }

    private static <T> T value(String code, Map<String, String> fields, String name, Function<String, T> parser) {
        String raw = fields.get(name);
        if (raw == null) {
            return null;
        }
        try {
            return parser.apply(raw);
        } catch (IllegalArgumentException | DateTimeParseException e) {
            throw new CatalogueException(code + " has an invalid value for " + name + ": " + raw, e);
        }
    }

    private static String text(Map<String, String> fields, String name) {
        String raw = fields.get(name);
        return raw == null ? null : unescape(raw);
    }

    private static String unescape(String raw) {
        StringBuilder text = new StringBuilder();
        for (int i = 0; i < raw.length(); i++) {
            char c = raw.charAt(i);
            if (c != '\\' || i + 1 == raw.length()) {
                text.append(c);
                continue;
            }
            i++;
            switch (raw.charAt(i)) {
                case 'n' -> text.append('\n');
                case 't' -> text.append('\t');
                case '\\' -> text.append('\\');
                default -> text.append(c).append(raw.charAt(i));
            }
        }
        return text.toString();
    }
}
