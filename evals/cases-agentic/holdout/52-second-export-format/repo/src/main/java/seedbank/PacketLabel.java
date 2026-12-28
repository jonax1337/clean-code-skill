package seedbank;

/** The label that goes on the packet of one accession. */
public class PacketLabel {
    private static final String NOT_RECORDED = "not recorded";

    public String print(Accession accession) {
        return String.join(
                "\n",
                accession.code() + "  " + accession.species(),
                "Collected: " + orNotRecorded(Display.date(accession.collectedOn())),
                "Locality:  " + orNotRecorded(Display.singleLine(accession.locality())),
                "Seeds:     " + accession.seeds(),
                "");
    }

    private static String orNotRecorded(String value) {
        return value.isEmpty() ? NOT_RECORDED : value;
    }
}
