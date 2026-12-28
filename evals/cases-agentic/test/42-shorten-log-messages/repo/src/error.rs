use std::fmt;
use std::io;

#[derive(Debug)]
pub enum Error {
    InvalidSeverity(String),
    InvalidDevice(String),
    InvalidReference(String),
    EmptyText,
    MalformedFrame(String),
    /// A journal line that cannot be read, with its line number starting at 1.
    MalformedJournal {
        line: usize,
        reason: Box<Error>,
    },
    UnknownReference(String),
    Usage,
    Io(io::Error),
}

impl fmt::Display for Error {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Error::InvalidSeverity(value) => {
                write!(f, "unknown severity {value:?}, expected info, warn or crit")
            }
            Error::InvalidDevice(value) => write!(f, "invalid device name {value:?}"),
            Error::InvalidReference(value) => write!(f, "invalid reference {value:?}"),
            Error::EmptyText => write!(f, "the alert text is empty"),
            Error::MalformedFrame(frame) => write!(f, "malformed frame {frame:?}"),
            Error::MalformedJournal { line, reason } => write!(f, "journal line {line}: {reason}"),
            Error::UnknownReference(reference) => write!(f, "no open alert {reference}"),
            Error::Usage => write!(f, "{}", crate::cli::USAGE),
            Error::Io(error) => write!(f, "{error}"),
        }
    }
}

impl std::error::Error for Error {}

impl From<io::Error> for Error {
    fn from(error: io::Error) -> Self {
        Error::Io(error)
    }
}
