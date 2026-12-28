use std::fs;
use std::io::{self, ErrorKind};
use std::process::ExitCode;

use frostwatch::{cli, Error, Journal};

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let args: Vec<&str> = args.iter().map(String::as_str).collect();
    match run(&args) {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            eprintln!("frostwatch: {error}");
            ExitCode::FAILURE
        }
    }
}

fn run(args: &[&str]) -> Result<(), Error> {
    let (path, command) = args.split_first().ok_or(Error::Usage)?;
    let mut journal = read_journal(path)?;
    cli::run(command, &mut journal, &mut io::stdout())?;
    fs::write(path, journal.to_string())?;
    Ok(())
}

fn read_journal(path: &str) -> Result<Journal, Error> {
    match fs::read_to_string(path) {
        Ok(text) => text.parse(),
        Err(error) if error.kind() == ErrorKind::NotFound => Ok(Journal::default()),
        Err(error) => Err(error.into()),
    }
}
