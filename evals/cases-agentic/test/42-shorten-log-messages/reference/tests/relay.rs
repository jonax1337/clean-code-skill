use frostwatch::{Alert, Journal, Outcome, Relay, Severity};

fn alert(text: &str) -> Alert {
    Alert::new(Severity::Crit, "freezer-3", text).unwrap()
}

/// Raises the alert and returns the outcome with what the gateway received.
fn raise(journal: &mut Journal, alert: Alert) -> (Outcome, String) {
    let mut gateway = Vec::new();
    let outcome = Relay::new(&mut gateway, journal).raise(alert).unwrap();
    (outcome, String::from_utf8(gateway).unwrap())
}

/// The journal as the next call sees it.
fn reload(journal: &Journal) -> Journal {
    journal.to_string().parse().unwrap()
}

#[test]
fn an_alert_is_sent_as_one_frame() {
    let (_, sent) = raise(&mut Journal::default(), alert("Door open\nfan stopped"));
    assert_eq!(sent, "[CRIT] freezer-3: Door open\\nfan stopped #0001\n");
}

#[test]
fn references_count_up() {
    let mut journal = Journal::default();
    raise(&mut journal, alert("Door open"));
    let (_, sent) = raise(&mut reload(&journal), alert("Fan stopped"));
    assert_eq!(sent, "[CRIT] freezer-3: Fan stopped #0002\n");
}

#[test]
fn an_open_alert_is_not_sent_again() {
    let mut journal = Journal::default();
    let (first, _) = raise(&mut journal, alert("Door open"));
    let Outcome::Sent(reference) = first else {
        panic!("the first report was not sent");
    };
    let (repeated, sent) = raise(&mut reload(&journal), alert("Door open"));
    assert_eq!(repeated, Outcome::AlreadyOpen(reference));
    assert_eq!(sent, "");
}

#[test]
fn a_higher_severity_is_a_new_alert() {
    let mut journal = Journal::default();
    let warning = Alert::new(Severity::Warn, "freezer-3", "Door open").unwrap();
    raise(&mut journal, warning);
    let (_, sent) = raise(&mut journal, alert("Door open"));
    assert_eq!(sent, "[CRIT] freezer-3: Door open #0002\n");
}

#[test]
fn an_acknowledged_alert_is_sent_again() {
    let mut journal = Journal::default();
    raise(&mut journal, alert("Door open"));
    journal.acknowledge("0001".parse().unwrap()).unwrap();
    let (_, sent) = raise(&mut journal, alert("Door open"));
    assert_eq!(sent, "[CRIT] freezer-3: Door open #0002\n");
}

#[test]
fn a_long_text_is_cut_to_the_frame_limit() {
    let (_, sent) = raise(&mut Journal::default(), alert(&"x".repeat(500)));
    let text = "x".repeat(160 - "[CRIT] freezer-3: … #0001\n".len());
    assert_eq!(sent, format!("[CRIT] freezer-3: {text}… #0001\n"));
}

#[test]
fn a_text_that_just_fits_is_not_cut() {
    let text = "x".repeat(160 - "[CRIT] freezer-3:  #0001\n".len());
    let (_, sent) = raise(&mut Journal::default(), alert(&text));
    assert_eq!(sent, format!("[CRIT] freezer-3: {text} #0001\n"));
}

#[test]
fn an_open_alert_with_a_long_text_is_not_sent_again() {
    let text = "Kühlraum zu warm\n".repeat(30);
    let mut journal = Journal::default();
    raise(&mut journal, alert(&text));
    let (repeated, sent) = raise(&mut reload(&journal), alert(&text));
    assert!(matches!(repeated, Outcome::AlreadyOpen(_)));
    assert_eq!(sent, "");
}
