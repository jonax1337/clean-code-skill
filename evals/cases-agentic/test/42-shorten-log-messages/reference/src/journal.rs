//! What was raised and acknowledged so far, kept as text between two calls.

use std::fmt;
use std::str::FromStr;

use crate::alert::{Alert, Reference};
use crate::error::Error;
use crate::frame;

const ACK_PREFIX: &str = "ack ";

#[derive(Debug, Clone)]
enum Event {
    Raised(Reference, Alert),
    Acknowledged(Reference),
}

#[derive(Debug, Clone, Default)]
pub struct Journal {
    events: Vec<Event>,
}

impl Journal {
    /// The alerts nobody has acknowledged yet, oldest first.
    pub fn open_alerts(&self) -> Vec<(Reference, &Alert)> {
        let mut open: Vec<(Reference, &Alert)> = Vec::new();
        for event in &self.events {
            match event {
                Event::Raised(reference, alert) => open.push((*reference, alert)),
                Event::Acknowledged(reference) => open.retain(|(other, _)| other != reference),
            }
        }
        open
    }

    /// The reference under which the same alert is still open.
    ///
    /// Compares frames, because a long text read from the journal is already cut.
    pub fn find_open(&self, alert: &Alert) -> Option<Reference> {
        self.open_alerts()
            .into_iter()
            .find(|(reference, open)| {
                frame::encode(*reference, open) == frame::encode(*reference, alert)
            })
            .map(|(reference, _)| reference)
    }

    pub fn next_reference(&self) -> Reference {
        self.events
            .iter()
            .rev()
            .find_map(|event| match event {
                Event::Raised(reference, _) => Some(reference.next()),
                Event::Acknowledged(_) => None,
            })
            .unwrap_or(Reference::FIRST)
    }

    pub fn record(&mut self, reference: Reference, alert: Alert) {
        self.events.push(Event::Raised(reference, alert));
    }

    pub fn acknowledge(&mut self, reference: Reference) -> Result<(), Error> {
        if !self
            .open_alerts()
            .iter()
            .any(|(open, _)| *open == reference)
        {
            return Err(Error::UnknownReference(reference.to_string()));
        }
        self.events.push(Event::Acknowledged(reference));
        Ok(())
    }
}

impl fmt::Display for Journal {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        for event in &self.events {
            match event {
                Event::Raised(reference, alert) => {
                    writeln!(f, "{}", frame::encode(*reference, alert))?
                }
                Event::Acknowledged(reference) => writeln!(f, "{ACK_PREFIX}{reference}")?,
            }
        }
        Ok(())
    }
}

impl FromStr for Journal {
    type Err = Error;

    fn from_str(text: &str) -> Result<Self, Error> {
        let events = text
            .lines()
            .enumerate()
            .map(|(index, line)| {
                parse_event(line).map_err(|reason| Error::MalformedJournal {
                    line: index + 1,
                    reason: Box::new(reason),
                })
            })
            .collect::<Result<_, _>>()?;
        Ok(Journal { events })
    }
}

fn parse_event(line: &str) -> Result<Event, Error> {
    match line.strip_prefix(ACK_PREFIX) {
        Some(reference) => Ok(Event::Acknowledged(reference.parse()?)),
        None => frame::decode(line).map(|(reference, alert)| Event::Raised(reference, alert)),
    }
}
