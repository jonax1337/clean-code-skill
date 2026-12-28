use std::fmt;
use std::str::FromStr;

use crate::error::Error;

const MAX_DEVICE_LEN: usize = 24;
const REFERENCE_DIGITS: usize = 4;
const REFERENCE_COUNT: u16 = 10_000;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Severity {
    Info,
    Warn,
    Crit,
}

impl fmt::Display for Severity {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(match self {
            Severity::Info => "INFO",
            Severity::Warn => "WARN",
            Severity::Crit => "CRIT",
        })
    }
}

impl FromStr for Severity {
    type Err = Error;

    fn from_str(value: &str) -> Result<Self, Error> {
        match value.to_ascii_lowercase().as_str() {
            "info" => Ok(Severity::Info),
            "warn" => Ok(Severity::Warn),
            "crit" => Ok(Severity::Crit),
            _ => Err(Error::InvalidSeverity(value.to_string())),
        }
    }
}

/// The four-digit number a technician answers a page with.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Reference(u16);

impl Reference {
    pub const FIRST: Reference = Reference(1);

    /// The reference after this one; after 9999 the count starts again at 0000.
    pub fn next(self) -> Reference {
        Reference((self.0 + 1) % REFERENCE_COUNT)
    }
}

impl fmt::Display for Reference {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "#{:0width$}", self.0, width = REFERENCE_DIGITS)
    }
}

impl FromStr for Reference {
    type Err = Error;

    /// Accepts the reference with or without its `#`.
    fn from_str(value: &str) -> Result<Self, Error> {
        let digits = value.strip_prefix('#').unwrap_or(value);
        if digits.len() != REFERENCE_DIGITS || !digits.bytes().all(|b| b.is_ascii_digit()) {
            return Err(Error::InvalidReference(value.to_string()));
        }
        digits
            .parse()
            .map(Reference)
            .map_err(|_| Error::InvalidReference(value.to_string()))
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Alert {
    severity: Severity,
    device: String,
    text: String,
}

impl Alert {
    pub fn new(severity: Severity, device: &str, text: &str) -> Result<Alert, Error> {
        if !is_device_name(device) {
            return Err(Error::InvalidDevice(device.to_string()));
        }
        if text.trim().is_empty() {
            return Err(Error::EmptyText);
        }
        Ok(Alert {
            severity,
            device: device.to_string(),
            text: text.to_string(),
        })
    }

    pub fn severity(&self) -> Severity {
        self.severity
    }

    pub fn device(&self) -> &str {
        &self.device
    }

    pub fn text(&self) -> &str {
        &self.text
    }
}

fn is_device_name(name: &str) -> bool {
    (1..=MAX_DEVICE_LEN).contains(&name.len())
        && name.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-')
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn device_names_are_limited() {
        let longest = "a".repeat(24);
        assert!(Alert::new(Severity::Info, &longest, "x").is_ok());
        for device in ["", "cold room", "a:b", "kühlraum", &"a".repeat(25)] {
            assert!(Alert::new(Severity::Info, device, "x").is_err(), "{device}");
        }
    }

    #[test]
    fn blank_text_is_rejected() {
        assert!(matches!(
            Alert::new(Severity::Info, "freezer-3", " \n"),
            Err(Error::EmptyText)
        ));
    }

    #[test]
    fn references_wrap_around() {
        let last: Reference = "9999".parse().unwrap();
        assert_eq!(last.next().to_string(), "#0000");
    }

    #[test]
    fn references_need_four_digits() {
        assert_eq!("#0042".parse::<Reference>().unwrap().to_string(), "#0042");
        for value in ["42", "#00042", "00a1", "+123", ""] {
            assert!(value.parse::<Reference>().is_err(), "{value}");
        }
    }
}
