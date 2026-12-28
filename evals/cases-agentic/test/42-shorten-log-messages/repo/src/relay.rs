use std::io::Write;

use crate::alert::{Alert, Reference};
use crate::error::Error;
use crate::frame;
use crate::journal::Journal;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Outcome {
    Sent(Reference),
    /// The same alert is still open under this reference, so nobody was paged again.
    AlreadyOpen(Reference),
}

/// Sends alerts to the gateway and keeps the journal up to date.
pub struct Relay<'a, W: Write> {
    gateway: W,
    journal: &'a mut Journal,
}

impl<'a, W: Write> Relay<'a, W> {
    pub fn new(gateway: W, journal: &'a mut Journal) -> Self {
        Relay { gateway, journal }
    }

    pub fn raise(&mut self, alert: Alert) -> Result<Outcome, Error> {
        if let Some(reference) = self.journal.find_open(&alert) {
            return Ok(Outcome::AlreadyOpen(reference));
        }
        let reference = self.journal.next_reference();
        writeln!(self.gateway, "{}", frame::encode(reference, &alert))?;
        self.gateway.flush()?;
        self.journal.record(reference, alert);
        Ok(Outcome::Sent(reference))
    }
}
