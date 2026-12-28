use std::collections::BTreeMap;

use crate::error::Error;
use crate::journal::Entry;
use crate::name::Name;

const DEFAULT_UNIT: &str = "pcs";

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Part {
    pub quantity: u32,
    pub unit: String,
}

/// The parts in the workshop and what is on hold, by part and job.
///
/// Every change returns the journal entry that `revert` needs to take it back.
#[derive(Debug, Default, PartialEq, Eq)]
pub struct Stock {
    pub parts: BTreeMap<Name, Part>,
    pub holds: BTreeMap<(Name, Name), u32>,
}

impl Stock {
    pub fn add(&mut self, name: &Name, quantity: u32, unit: Option<&str>) -> Result<Entry, Error> {
        let created = !self.parts.contains_key(name);
        let part = self.parts.entry(name.clone()).or_insert_with(|| Part {
            quantity: 0,
            unit: unit.unwrap_or(DEFAULT_UNIT).to_string(),
        });
        if let Some(given) = unit.filter(|given| *given != part.unit) {
            return Err(Error::UnitMismatch {
                part: name.to_string(),
                unit: part.unit.clone(),
                given: given.to_string(),
            });
        }
        part.quantity = part
            .quantity
            .checked_add(quantity)
            .ok_or_else(|| Error::TooMuch(name.to_string()))?;
        Ok(Entry::Added { part: name.clone(), quantity, unit: part.unit.clone(), created })
    }

    pub fn take(&mut self, name: &Name, quantity: u32) -> Result<Entry, Error> {
        self.ensure_free(name, quantity)?;
        let part = self.part_mut(name)?;
        part.quantity -= quantity;
        Ok(Entry::Taken { part: name.clone(), quantity, unit: part.unit.clone() })
    }

    pub fn hold(&mut self, name: &Name, quantity: u32, job: &Name) -> Result<Entry, Error> {
        self.ensure_free(name, quantity)?;
        let unit = self.part(name)?.unit.clone();
        *self.holds.entry((name.clone(), job.clone())).or_insert(0) += quantity;
        Ok(Entry::Held { part: name.clone(), quantity, unit, job: job.clone() })
    }

    pub fn release(&mut self, name: &Name, job: &Name) -> Result<Entry, Error> {
        let unit = self.part(name)?.unit.clone();
        let quantity = self
            .holds
            .remove(&(name.clone(), job.clone()))
            .ok_or_else(|| Error::NoHold { part: name.to_string(), job: job.to_string() })?;
        Ok(Entry::Released { part: name.clone(), quantity, unit, job: job.clone() })
    }

    /// Takes back the latest change, given its journal entry.
    pub fn revert(&mut self, entry: &Entry) {
        match entry {
            Entry::Added { part, created: true, .. } => {
                self.parts.remove(part);
            }
            Entry::Added { part, quantity, created: false, .. } => self.change_quantity(part, |q| q - quantity),
            Entry::Taken { part, quantity, .. } => self.change_quantity(part, |q| q + quantity),
            Entry::Held { part, quantity, job, .. } => self.reduce_hold(part, job, *quantity),
            Entry::Released { part, quantity, job, .. } => {
                self.holds.insert((part.clone(), job.clone()), *quantity);
            }
        }
    }

    pub fn held(&self, name: &Name) -> u32 {
        self.holds
            .iter()
            .filter(|((part, _), _)| part == name)
            .map(|(_, quantity)| quantity)
            .sum()
    }

    fn ensure_free(&self, name: &Name, wanted: u32) -> Result<(), Error> {
        let free = self.part(name)?.quantity - self.held(name);
        if wanted > free {
            return Err(Error::NotEnough { part: name.to_string(), free, wanted });
        }
        Ok(())
    }

    fn part(&self, name: &Name) -> Result<&Part, Error> {
        self.parts.get(name).ok_or_else(|| Error::UnknownPart(name.to_string()))
    }

    fn part_mut(&mut self, name: &Name) -> Result<&mut Part, Error> {
        self.parts.get_mut(name).ok_or_else(|| Error::UnknownPart(name.to_string()))
    }

    fn change_quantity(&mut self, name: &Name, change: impl Fn(u32) -> u32) {
        if let Some(part) = self.parts.get_mut(name) {
            part.quantity = change(part.quantity);
        }
    }

    fn reduce_hold(&mut self, part: &Name, job: &Name, quantity: u32) {
        let key = (part.clone(), job.clone());
        if let Some(held) = self.holds.get_mut(&key) {
            *held -= quantity;
            if *held == 0 {
                self.holds.remove(&key);
            }
        }
    }
}
