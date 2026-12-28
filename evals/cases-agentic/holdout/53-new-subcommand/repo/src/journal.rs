use std::fmt;

use crate::error::Error;
use crate::name::Name;

/// One change to the stock, with everything needed to take it back.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Entry {
    Added { part: Name, quantity: u32, unit: String, created: bool },
    Taken { part: Name, quantity: u32, unit: String },
    Held { part: Name, quantity: u32, unit: String, job: Name },
    Released { part: Name, quantity: u32, unit: String, job: Name },
}

impl Entry {
    /// The fields of the entry's line in the data file; `from_fields` reads them back.
    pub fn to_fields(&self) -> Vec<String> {
        match self {
            Entry::Added { part, quantity, unit, created } => {
                let kind = if *created { "create" } else { "add" };
                vec![kind.to_string(), part.to_string(), quantity.to_string(), unit.clone()]
            }
            Entry::Taken { part, quantity, unit } => {
                vec!["take".to_string(), part.to_string(), quantity.to_string(), unit.clone()]
            }
            Entry::Held { part, quantity, unit, job } => {
                vec!["hold".to_string(), part.to_string(), quantity.to_string(), unit.clone(), job.to_string()]
            }
            Entry::Released { part, quantity, unit, job } => {
                vec!["release".to_string(), part.to_string(), quantity.to_string(), unit.clone(), job.to_string()]
            }
        }
    }

    pub fn from_fields(fields: &[&str]) -> Result<Entry, Error> {
        let corrupt = || Error::CorruptLine(fields.join("\t"));
        let number = |text: &str| text.parse::<u32>().map_err(|_| corrupt());
        let entry = match fields {
            [kind @ ("create" | "add"), part, quantity, unit] => Entry::Added {
                part: Name::parse(part)?,
                quantity: number(quantity)?,
                unit: unit.to_string(),
                created: *kind == "create",
            },
            ["take", part, quantity, unit] => Entry::Taken {
                part: Name::parse(part)?,
                quantity: number(quantity)?,
                unit: unit.to_string(),
            },
            ["hold", part, quantity, unit, job] => Entry::Held {
                part: Name::parse(part)?,
                quantity: number(quantity)?,
                unit: unit.to_string(),
                job: Name::parse(job)?,
            },
            ["release", part, quantity, unit, job] => Entry::Released {
                part: Name::parse(part)?,
                quantity: number(quantity)?,
                unit: unit.to_string(),
                job: Name::parse(job)?,
            },
            _ => return Err(corrupt()),
        };
        Ok(entry)
    }
}

impl fmt::Display for Entry {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Entry::Added { part, quantity, unit, .. } => write!(f, "added {quantity} {unit} of {part}"),
            Entry::Taken { part, quantity, unit } => write!(f, "took {quantity} {unit} of {part}"),
            Entry::Held { part, quantity, unit, job } => {
                write!(f, "held {quantity} {unit} of {part} for {job}")
            }
            Entry::Released { part, quantity, unit, job } => {
                write!(f, "released {quantity} {unit} of {part} from {job}")
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn name(text: &str) -> Name {
        Name::parse(text).unwrap()
    }

    #[test]
    fn entries_survive_the_data_file() {
        let (part, unit) = (name("chain"), "m".to_string());
        let entries = [
            Entry::Added { part: part.clone(), quantity: 3, unit: unit.clone(), created: true },
            Entry::Added { part: part.clone(), quantity: 3, unit: unit.clone(), created: false },
            Entry::Taken { part: part.clone(), quantity: 1, unit: unit.clone() },
            Entry::Held { part: part.clone(), quantity: 2, unit: unit.clone(), job: name("job-4") },
            Entry::Released { part, quantity: 2, unit, job: name("job-4") },
        ];
        for entry in entries {
            let fields = entry.to_fields();
            let fields: Vec<&str> = fields.iter().map(String::as_str).collect();
            assert_eq!(Entry::from_fields(&fields), Ok(entry));
        }
    }

    #[test]
    fn unknown_entries_are_reported() {
        assert_eq!(
            Entry::from_fields(&["paint", "frame"]),
            Err(Error::CorruptLine("paint\tframe".to_string()))
        );
    }
}
