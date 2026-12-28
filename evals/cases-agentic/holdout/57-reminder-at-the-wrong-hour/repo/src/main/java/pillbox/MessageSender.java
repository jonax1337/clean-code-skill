package pillbox;

/** Delivers a text message to an owner's phone. */
public interface MessageSender {
    void send(Owner owner, String text);
}
