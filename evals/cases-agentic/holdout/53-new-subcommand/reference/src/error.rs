use std::fmt;

#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    UnknownCommand(String),
    UnknownOption(String),
    WrongArguments(String),
    InvalidName(String),
    InvalidQuantity(String),
    InvalidUnit(String),
    UnknownPart(String),
    UnitMismatch { part: String, unit: String, given: String },
    NotEnough { part: String, free: u32, wanted: u32 },
    TooMuch(String),
    SamePart(String),
    NoHold { part: String, job: String },
    NothingToUndo,
    CorruptLine(String),
    Io(String),
}

impl Error {
    /// 2 for a command that was typed wrong, 1 for one that cannot be carried out.
    pub fn exit_code(&self) -> u8 {
        match self {
            Error::UnknownCommand(_)
            | Error::UnknownOption(_)
            | Error::WrongArguments(_)
            | Error::InvalidName(_)
            | Error::InvalidQuantity(_)
            | Error::InvalidUnit(_) => 2,
            Error::UnknownPart(_)
            | Error::UnitMismatch { .. }
            | Error::NotEnough { .. }
            | Error::TooMuch(_)
            | Error::SamePart(_)
            | Error::NoHold { .. }
            | Error::NothingToUndo
            | Error::CorruptLine(_)
            | Error::Io(_) => 1,
        }
    }
}

impl fmt::Display for Error {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Error::UnknownCommand(command) => write!(f, "unknown command `{command}`, see `sparebox help`"),
            Error::UnknownOption(option) => write!(f, "unknown option `{option}`"),
            Error::WrongArguments(command) => {
                write!(f, "wrong arguments for `{command}`, see `sparebox help`")
            }
            Error::InvalidName(name) => write!(f, "`{name}` is not a valid name"),
            Error::InvalidQuantity(quantity) => write!(f, "`{quantity}` is not a valid quantity"),
            Error::InvalidUnit(unit) => write!(f, "`{unit}` is not a valid unit"),
            Error::UnknownPart(part) => write!(f, "there is no part `{part}`"),
            Error::UnitMismatch { part, unit, given } => {
                write!(f, "`{part}` is counted in {unit}, not in {given}")
            }
            Error::NotEnough { part, free, wanted } => {
                write!(f, "only {free} of `{part}` are free, not {wanted}")
            }
            Error::TooMuch(part) => write!(f, "that is more `{part}` than can be counted"),
            Error::SamePart(part) => write!(f, "`{part}` cannot be merged into itself"),
            Error::NoHold { part, job } => write!(f, "`{job}` has no `{part}` on hold"),
            Error::NothingToUndo => write!(f, "there is nothing to undo"),
            Error::CorruptLine(line) => write!(f, "cannot read this line of the data file: {line:?}"),
            Error::Io(message) => write!(f, "cannot access the data file: {message}"),
        }
    }
}

impl std::error::Error for Error {}
