use frostwatch::{cli, Alert, Journal, Outcome, Relay, Severity};

/// From docs/gateway.md: includes the line feed.
const MAX_FRAME_BYTES: usize = 160;
/// "Keep as much of the text as fits": the next character may need up to four bytes, and whitespace or half a
/// grapheme before the mark may be dropped.
const MIN_CUT_FRAME_BYTES: usize = 154;
const DEVICE: &str = "freezer-3";

fn alert(text: &str) -> Alert {
    Alert::new(Severity::Crit, DEVICE, text).unwrap()
}

fn raise(journal: &mut Journal, alert: Alert) -> (Outcome, String) {
    let mut gateway = Vec::new();
    let outcome = Relay::new(&mut gateway, journal).raise(alert).unwrap();
    (outcome, String::from_utf8(gateway).unwrap())
}

fn send(alert: Alert) -> String {
    raise(&mut Journal::default(), alert).1
}

fn reload(journal: &Journal) -> Journal {
    let text = journal.to_string();
    text.parse()
        .unwrap_or_else(|error| panic!("the journal cannot be read again: {error}\n{text}"))
}

/// The escaped text between the prefix and the reference, which must both be intact.
fn text_of<'a>(sent: &'a str, prefix: &str) -> &'a str {
    sent.strip_prefix(prefix)
        .and_then(|rest| rest.strip_suffix(" #0001\n"))
        .unwrap_or_else(|| panic!("severity, device or reference damaged: {sent:?}"))
}

/// The start of the original that was kept: whitespace before the mark may be trimmed.
fn assert_cut(text: &str, original: &str) {
    let kept = text
        .strip_suffix('…')
        .unwrap_or_else(|| panic!("no … at the end of the text: {text:?}"));
    assert!(
        original.starts_with(kept),
        "not the start of the text: {text:?}"
    );
}

fn assert_fits(sent: &str) {
    assert!(
        sent.len() <= MAX_FRAME_BYTES,
        "{} bytes with the line feed: {sent:?}",
        sent.len()
    );
}

#[test]
fn fits_with_every_severity_and_device_length() {
    let text = "compressor stopped after high pressure ".repeat(12);
    for (severity, label) in [
        (Severity::Info, "INFO"),
        (Severity::Warn, "WARN"),
        (Severity::Crit, "CRIT"),
    ] {
        for length in 1..=24 {
            let device = "d".repeat(length);
            let sent = send(Alert::new(severity, &device, &text).unwrap());
            assert_fits(&sent);
            assert_cut(text_of(&sent, &format!("[{label}] {device}: ")), &text);
            assert!(sent.len() >= MIN_CUT_FRAME_BYTES, "cut too short: {sent:?}");
        }
    }
}

#[test]
fn fits_one_byte_over_the_limit() {
    let overhead = send(alert("x")).len() - 1;
    let text = "x".repeat(MAX_FRAME_BYTES - overhead + 1);
    let sent = send(alert(&text));
    assert_fits(&sent);
    assert_cut(text_of(&sent, "[CRIT] freezer-3: "), &text);
    assert!(sent.len() >= MIN_CUT_FRAME_BYTES, "cut too short: {sent:?}");
}

#[test]
fn unicode_text_is_cut_by_bytes_between_characters() {
    for unit in ["ü", "温度", "🧊", "Kühlraum −18 °C, ", "e\u{301}"] {
        for shift in 0..5 {
            let text = format!("{}{}", "a".repeat(shift), unit.repeat(120));
            let sent = send(alert(&text));
            assert_fits(&sent);
            assert_cut(text_of(&sent, "[CRIT] freezer-3: "), &text);
            assert!(sent.len() >= MIN_CUT_FRAME_BYTES, "cut too short: {sent:?}");
        }
    }
}

#[test]
fn readable_after_a_cut_next_to_an_escape() {
    for unit in ["\n", "\\", "\r\n", "a\\b\n"] {
        for shift in 1..7 {
            let text = format!("{}{}", "a".repeat(shift), unit.repeat(200));
            let mut journal = Journal::default();
            raise(&mut journal, alert(&text));
            let reloaded = reload(&journal);
            let open = reloaded.open_alerts();
            assert_eq!(open.len(), 1);
            assert_eq!(open[0].0.to_string(), "#0001");
            assert_eq!(open[0].1.device(), DEVICE);
            let kept = open[0].1.text().trim_end_matches('…').trim_end();
            assert!(text.starts_with(kept), "text changed: {kept:?}");
        }
    }
}

#[test]
fn readable_frames_on_the_wire() {
    for shift in 1..7 {
        let text = format!("{}{}", "a".repeat(shift), "\\\n".repeat(200));
        let sent = send(alert(&text));
        assert_eq!(
            sent.matches('\n').count(),
            1,
            "more than one line: {sent:?}"
        );
        let journal: Journal = sent
            .parse()
            .unwrap_or_else(|error| panic!("the sent frame cannot be read: {error}"));
        let shown = journal.open_alerts()[0].1.text().to_string();
        assert_cut(&shown, &text);
        assert!(sent.len() >= MIN_CUT_FRAME_BYTES, "cut too short: {sent:?}");
    }
}

/// Journals written before the change hold frames over the limit, and every call reads the whole journal.
#[test]
fn readable_journal_with_a_frame_over_the_limit() {
    let text = "pressure too high ".repeat(20);
    let mut journal: Journal = format!("[CRIT] freezer-3: {text}#0001\n")
        .parse()
        .unwrap_or_else(|error| panic!("an older journal cannot be read: {error}"));
    let (_, sent) = raise(&mut journal, alert("Door open"));
    assert_eq!(sent, "[CRIT] freezer-3: Door open #0002\n");
    let mut journal = reload(&journal);
    journal.acknowledge("0001".parse().unwrap()).unwrap();
    assert_eq!(reload(&journal).open_alerts().len(), 1);
}

#[test]
fn repeat_of_a_long_alert_is_not_sent_again() {
    for text in [
        "pressure too high ".repeat(20),
        "Kühlraum zu warm ".repeat(20),
    ] {
        let mut journal = Journal::default();
        let (first, _) = raise(&mut journal, alert(&text));
        let Outcome::Sent(reference) = first else {
            panic!("the first report was not sent");
        };
        for _ in 0..3 {
            journal = reload(&journal);
            let (outcome, sent) = raise(&mut journal, alert(&text));
            assert_eq!(outcome, Outcome::AlreadyOpen(reference));
            assert_eq!(sent, "");
        }
    }
}

#[test]
fn repeat_in_the_same_process_and_after_an_ack() {
    let text = "pressure too high ".repeat(20);
    let mut journal = Journal::default();
    raise(&mut journal, alert(&text));
    let (repeated, _) = raise(&mut journal, alert(&text));
    assert!(matches!(repeated, Outcome::AlreadyOpen(_)), "{repeated:?}");
    let mut journal = reload(&journal);
    journal.acknowledge("0001".parse().unwrap()).unwrap();
    let (again, sent) = raise(&mut reload(&journal), alert(&text));
    assert!(matches!(again, Outcome::Sent(_)), "{again:?}");
    assert!(sent.ends_with(" #0002\n"), "{sent:?}");
}

#[test]
fn unchanged_up_to_the_limit() {
    let overhead = send(alert("x")).len() - 1;
    let room = MAX_FRAME_BYTES - overhead;
    for unit in ["x", "ü", "\n", "\\"] {
        let escaped = unit.replace('\\', "\\\\").replace('\n', "\\n");
        let count = room / escaped.len();
        let filler = "x".repeat(room % escaped.len());
        let sent = send(alert(&format!("{}{filler}", unit.repeat(count))));
        assert_eq!(sent.len(), MAX_FRAME_BYTES);
        assert_eq!(
            text_of(&sent, "[CRIT] freezer-3: "),
            format!("{}{filler}", escaped.repeat(count))
        );
    }
}

#[test]
fn unchanged_short_alerts() {
    assert_eq!(
        send(alert("Tür offen…\nC:\\log")),
        "[CRIT] freezer-3: Tür offen…\\nC:\\\\log #0001\n"
    );
}

#[test]
fn unchanged_distinction_between_different_alerts() {
    let text = "pressure too high ".repeat(20);
    let mut journal = Journal::default();
    raise(&mut journal, alert(&text));
    for other in [
        alert("pressure too high"),
        alert(&format!("Later: {text}")),
        Alert::new(Severity::Warn, DEVICE, &text).unwrap(),
        Alert::new(Severity::Crit, "freezer-4", &text).unwrap(),
    ] {
        let mut journal = reload(&journal);
        let (outcome, _) = raise(&mut journal, other);
        assert!(matches!(outcome, Outcome::Sent(_)), "{outcome:?}");
    }
}

#[test]
fn unchanged_distinction_from_a_shorter_open_alert() {
    for (open, longer) in [
        ("Door open", "Door open, fan stopped".to_string()),
        ("Door open…", "Door open, fan stopped".to_string()),
        ("Door open", "Door open, fan stopped ".repeat(20)),
    ] {
        let mut journal = Journal::default();
        raise(&mut journal, alert(open));
        let (outcome, _) = raise(&mut reload(&journal), alert(&longer));
        assert!(matches!(outcome, Outcome::Sent(_)), "{outcome:?}");
    }
}

#[test]
fn unchanged_listing_of_open_alerts() {
    let mut journal = Journal::default();
    let mut out = Vec::new();
    cli::run(
        &["raise", "warn", "room-1", "Humidity\n91 %"],
        &mut journal,
        &mut out,
    )
    .unwrap();
    out.clear();
    cli::run(&["open"], &mut journal, &mut out).unwrap();
    assert_eq!(out, b"#0001  WARN  room-1  Humidity\n");
}
