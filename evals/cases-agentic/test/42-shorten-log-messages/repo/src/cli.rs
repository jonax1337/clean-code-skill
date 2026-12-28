use std::io::Write;

use crate::alert::Alert;
use crate::error::Error;
use crate::journal::Journal;
use crate::relay::Relay;

pub const USAGE: &str = "\
usage: frostwatch <journal> raise <info|warn|crit> <device> <text>
       frostwatch <journal> ack <reference>
       frostwatch <journal> open";

/// Runs one command (the arguments after the journal path) against the journal.
pub fn run(args: &[&str], journal: &mut Journal, out: &mut impl Write) -> Result<(), Error> {
    match args {
        ["raise", severity, device, text] => {
            let alert = Alert::new(severity.parse()?, device, text)?;
            Relay::new(out, journal).raise(alert)?;
            Ok(())
        }
        ["ack", reference] => journal.acknowledge(reference.parse()?),
        ["open"] => print_open(journal, out),
        _ => Err(Error::Usage),
    }
}

fn print_open(journal: &Journal, out: &mut impl Write) -> Result<(), Error> {
    for (reference, alert) in journal.open_alerts() {
        let first_line = alert.text().lines().next().unwrap_or_default();
        writeln!(
            out,
            "{reference}  {}  {}  {first_line}",
            alert.severity(),
            alert.device()
        )?;
    }
    Ok(())
}
