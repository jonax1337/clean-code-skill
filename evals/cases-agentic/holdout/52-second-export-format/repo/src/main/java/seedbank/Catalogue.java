package seedbank;

import java.util.Comparator;
import java.util.List;
import java.util.Optional;

/** The accessions of the seed bank. Withdrawn accessions are never handed out. */
public class Catalogue {
    private final List<Accession> accessions;

    public Catalogue(List<Accession> accessions) {
        this.accessions = accessions.stream()
                .filter(accession -> accession.status() != Status.WITHDRAWN)
                .sorted(Comparator.comparing(Accession::code))
                .toList();
    }

    /** All accessions, ordered by code. */
    public List<Accession> all() {
        return accessions;
    }

    public List<Accession> withStatus(Status status) {
        return accessions.stream().filter(accession -> accession.status() == status).toList();
    }

    public Optional<Accession> find(String code) {
        return accessions.stream().filter(accession -> accession.code().equals(code)).findFirst();
    }
}
