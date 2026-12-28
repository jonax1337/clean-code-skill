mod cli;
mod error;
mod journal;
mod name;
mod report;
mod stock;
mod store;

use std::path::Path;

use cli::{Command, Invocation};
use journal::Entry;
use store::Ledger;

pub use error::Error;

/// Runs one command against the data file and returns what should be printed.
pub fn run(args: &[&str], file: &Path) -> Result<String, Error> {
    let Invocation { command, dry_run } = cli::parse_args(args)?;
    let mut ledger = store::load(file)?;
    let output = execute(&command, &mut ledger)?;
    if !command.changes_stock() {
        return Ok(output);
    }
    if dry_run {
        return Ok(format!("dry run: {output}"));
    }
    store::save(file, &ledger)?;
    Ok(output)
}

fn execute(command: &Command, ledger: &mut Ledger) -> Result<String, Error> {
    let entry = match command {
        Command::Help => return Ok(cli::USAGE.to_string()),
        Command::List => return Ok(report::parts(&ledger.stock)),
        Command::Holds => return Ok(report::holds(&ledger.stock)),
        Command::History => return Ok(report::history(&ledger.journal)),
        Command::Undo => return undo(ledger),
        Command::Add { part, quantity, unit } => ledger.stock.add(part, *quantity, unit.as_deref())?,
        Command::Take { part, quantity } => ledger.stock.take(part, *quantity)?,
        Command::Hold { part, quantity, job } => ledger.stock.hold(part, *quantity, job)?,
        Command::Release { part, job } => ledger.stock.release(part, job)?,
        Command::Merge { from, into } => ledger.stock.merge(from, into)?,
    };
    Ok(record(ledger, entry))
}

fn record(ledger: &mut Ledger, entry: Entry) -> String {
    let output = format!("{entry}\n");
    ledger.journal.push(entry);
    output
}

fn undo(ledger: &mut Ledger) -> Result<String, Error> {
    let entry = ledger.journal.pop().ok_or(Error::NothingToUndo)?;
    ledger.stock.revert(&entry);
    Ok(format!("undone: {entry}\n"))
}
