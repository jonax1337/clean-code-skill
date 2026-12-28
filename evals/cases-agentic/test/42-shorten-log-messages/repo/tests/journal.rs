use frostwatch::{Error, Journal};

const NIGHT: &str = "\
[WARN] room-1: Humidity 91 % #0001
[CRIT] freezer-3: Door open\\nfan stopped #0002
ack #0001
";

#[test]
fn a_journal_reads_back_unchanged() {
    let journal: Journal = NIGHT.parse().unwrap();
    assert_eq!(journal.to_string(), NIGHT);
}

#[test]
fn acknowledged_alerts_are_not_open() {
    let journal: Journal = NIGHT.parse().unwrap();
    let open = journal.open_alerts();
    assert_eq!(open.len(), 1);
    assert_eq!(open[0].0.to_string(), "#0002");
    assert_eq!(open[0].1.text(), "Door open\nfan stopped");
}

#[test]
fn an_unreadable_line_is_reported_with_its_number() {
    let text = format!("{NIGHT}[CRIT] freezer\n");
    match text.parse::<Journal>() {
        Err(Error::MalformedJournal { line, .. }) => assert_eq!(line, 4),
        other => panic!("expected a malformed journal, got {other:?}"),
    }
}

#[test]
fn only_open_alerts_can_be_acknowledged() {
    let mut journal: Journal = NIGHT.parse().unwrap();
    for reference in ["0001", "0009"] {
        let result = journal.acknowledge(reference.parse().unwrap());
        assert!(
            matches!(result, Err(Error::UnknownReference(_))),
            "{reference}"
        );
    }
}
