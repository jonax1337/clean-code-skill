use std::fs;
use std::io::ErrorKind;
use std::path::Path;

use crate::error::Error;
use crate::journal::Entry;
use crate::name::Name;
use crate::stock::{Part, Stock};

/// Everything in the data file: the current stock and the changes that led to it, oldest first.
#[derive(Debug, Default)]
pub struct Ledger {
    pub stock: Stock,
    pub journal: Vec<Entry>,
}

/// Reads the data file. A missing file is an empty workshop.
pub fn load(file: &Path) -> Result<Ledger, Error> {
    let text = match fs::read_to_string(file) {
        Ok(text) => text,
        Err(error) if error.kind() == ErrorKind::NotFound => return Ok(Ledger::default()),
        Err(error) => return Err(Error::Io(error.to_string())),
    };
    let mut ledger = Ledger::default();
    for line in text.lines() {
        read_line(line, &mut ledger)?;
    }
    Ok(ledger)
}

/// Writes the data file through a temporary file, so a crash never leaves half of it.
pub fn save(file: &Path, ledger: &Ledger) -> Result<(), Error> {
    let temporary = file.with_extension("tmp");
    fs::write(&temporary, render(ledger))
        .and_then(|()| fs::rename(&temporary, file))
        .map_err(|error| Error::Io(error.to_string()))
}

fn read_line(line: &str, ledger: &mut Ledger) -> Result<(), Error> {
    let corrupt = || Error::CorruptLine(line.to_string());
    let number = |text: &str| text.parse::<u32>().map_err(|_| corrupt());
    let fields: Vec<&str> = line.split('\t').collect();
    match fields.as_slice() {
        ["part", name, quantity, unit] => {
            let part = Part { quantity: number(quantity)?, unit: unit.to_string() };
            ledger.stock.parts.insert(Name::parse(name)?, part);
        }
        ["hold", part, job, quantity] => {
            let key = (Name::parse(part)?, Name::parse(job)?);
            ledger.stock.holds.insert(key, number(quantity)?);
        }
        ["done", entry @ ..] => ledger.journal.push(Entry::from_fields(entry)?),
        _ => return Err(corrupt()),
    }
    Ok(())
}

fn render(ledger: &Ledger) -> String {
    let mut text = String::new();
    for (name, part) in &ledger.stock.parts {
        text += &format!("part\t{name}\t{}\t{}\n", part.quantity, part.unit);
    }
    for ((part, job), quantity) in &ledger.stock.holds {
        text += &format!("hold\t{part}\t{job}\t{quantity}\n");
    }
    for entry in &ledger.journal {
        text += &format!("done\t{}\n", entry.to_fields().join("\t"));
    }
    text
}
