package seedbank;

import java.math.BigDecimal;
import java.time.LocalDate;

/** One batch of seeds in the catalogue. A component that has not been recorded yet is {@code null}. */
public record Accession(
        String code,
        String species,
        String commonName,
        LocalDate collectedOn,
        String locality,
        Integer altitude,
        BigDecimal germination,
        int seeds,
        Status status,
        String notes) {}
