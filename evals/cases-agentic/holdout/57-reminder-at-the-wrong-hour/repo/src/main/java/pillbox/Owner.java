package pillbox;

import java.time.ZoneId;
import java.util.Objects;

public record Owner(String name, String phone, ZoneId zone) {

    public Owner {
        Objects.requireNonNull(name, "name");
        Objects.requireNonNull(phone, "phone");
        Objects.requireNonNull(zone, "zone");
    }
}
