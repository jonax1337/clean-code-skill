use crate::error::Error;
use crate::name::Name;

pub const USAGE: &str = "\
Usage: sparebox [--dry-run] <COMMAND>

Keeps track of the spare parts of a bicycle repair co-op.

Commands:
  add <PART> <QUANTITY> [UNIT]   Put stock in; a new part is created (default unit: pcs)
  take <PART> <QUANTITY>         Take stock out, as far as it is not on hold
  hold <PART> <QUANTITY> <JOB>   Reserve stock for a job
  release <PART> <JOB>           Give up what a job has on hold
  merge <FROM> <INTO>            Fold one part into another, with its stock and its holds
  list                           Show all parts
  holds                          Show what is on hold for which job
  history                        Show all changes, oldest first
  undo                           Take back the latest change
  help                           Show this help

Options:
  --dry-run                      Only print what a command would change
";

#[derive(Debug, PartialEq, Eq)]
pub enum Command {
    Add { part: Name, quantity: u32, unit: Option<String> },
    Take { part: Name, quantity: u32 },
    Hold { part: Name, quantity: u32, job: Name },
    Release { part: Name, job: Name },
    Merge { from: Name, into: Name },
    List,
    Holds,
    History,
    Undo,
    Help,
}

impl Command {
    /// Whether the data file has to be written after the command.
    pub fn changes_stock(&self) -> bool {
        matches!(
            self,
            Command::Add { .. }
                | Command::Take { .. }
                | Command::Hold { .. }
                | Command::Release { .. }
                | Command::Merge { .. }
                | Command::Undo
        )
    }
}

#[derive(Debug, PartialEq, Eq)]
pub struct Invocation {
    pub command: Command,
    pub dry_run: bool,
}

pub fn parse_args(args: &[&str]) -> Result<Invocation, Error> {
    let (options, words): (Vec<&str>, Vec<&str>) = args.iter().partition(|arg| arg.starts_with("--"));
    let mut dry_run = false;
    for option in options {
        match option {
            "--dry-run" => dry_run = true,
            "--help" => return Ok(Invocation { command: Command::Help, dry_run: false }),
            other => return Err(Error::UnknownOption(other.to_string())),
        }
    }
    let command = parse_command(&words)?;
    Ok(Invocation { command, dry_run })
}

fn parse_command(words: &[&str]) -> Result<Command, Error> {
    let command = match words {
        [] | ["help"] => Command::Help,
        ["add", part, quantity] => Command::Add {
            part: Name::parse(part)?,
            quantity: parse_quantity(quantity)?,
            unit: None,
        },
        ["add", part, quantity, unit] => Command::Add {
            part: Name::parse(part)?,
            quantity: parse_quantity(quantity)?,
            unit: Some(parse_unit(unit)?),
        },
        ["take", part, quantity] => Command::Take {
            part: Name::parse(part)?,
            quantity: parse_quantity(quantity)?,
        },
        ["hold", part, quantity, job] => Command::Hold {
            part: Name::parse(part)?,
            quantity: parse_quantity(quantity)?,
            job: Name::parse(job)?,
        },
        ["release", part, job] => Command::Release {
            part: Name::parse(part)?,
            job: Name::parse(job)?,
        },
        ["merge", from, into] => Command::Merge {
            from: Name::parse(from)?,
            into: Name::parse(into)?,
        },
        ["list"] => Command::List,
        ["holds"] => Command::Holds,
        ["history"] => Command::History,
        ["undo"] => Command::Undo,
        [command @ ("add" | "take" | "hold" | "release" | "merge" | "list" | "holds" | "history" | "undo" | "help"), ..] => {
            return Err(Error::WrongArguments(command.to_string()))
        }
        [other, ..] => return Err(Error::UnknownCommand(other.to_string())),
    };
    Ok(command)
}

fn parse_quantity(text: &str) -> Result<u32, Error> {
    match text.parse() {
        Ok(quantity) if quantity > 0 => Ok(quantity),
        _ => Err(Error::InvalidQuantity(text.to_string())),
    }
}

fn parse_unit(text: &str) -> Result<String, Error> {
    if !text.is_empty() && text.chars().all(char::is_alphabetic) {
        Ok(text.to_lowercase())
    } else {
        Err(Error::InvalidUnit(text.to_string()))
    }
}
