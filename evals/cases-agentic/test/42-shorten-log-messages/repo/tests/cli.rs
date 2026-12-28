use frostwatch::{cli, Error, Journal};

fn run(args: &[&str], journal: &mut Journal) -> Result<String, Error> {
    let mut out = Vec::new();
    cli::run(args, journal, &mut out)?;
    Ok(String::from_utf8(out).unwrap())
}

#[test]
fn raise_open_and_ack() {
    let mut journal = Journal::default();
    let sent = run(
        &["raise", "warn", "room-1", "Humidity 91 %\nsince 02:10"],
        &mut journal,
    );
    assert_eq!(
        sent.unwrap(),
        "[WARN] room-1: Humidity 91 %\\nsince 02:10 #0001\n"
    );
    assert_eq!(
        run(&["open"], &mut journal).unwrap(),
        "#0001  WARN  room-1  Humidity 91 %\n"
    );
    run(&["ack", "#0001"], &mut journal).unwrap();
    assert_eq!(run(&["open"], &mut journal).unwrap(), "");
}

#[test]
fn invalid_input_is_not_sent() {
    let mut journal = Journal::default();
    for args in [
        &["raise", "loud", "room-1", "x"][..],
        &["raise", "crit", "room 1", "x"],
        &["raise", "crit", "room-1", ""],
        &["raise", "crit"],
        &[],
    ] {
        assert!(run(args, &mut journal).is_err(), "{args:?}");
    }
    assert_eq!(journal.to_string(), "");
}
