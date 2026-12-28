use crate::journal::Entry;
use crate::stock::Stock;

pub fn parts(stock: &Stock) -> String {
    stock
        .parts
        .iter()
        .map(|(name, part)| {
            let held = match stock.held(name) {
                0 => String::new(),
                held => format!("  ({held} held)"),
            };
            format!("{name:<20} {:>5} {}{held}\n", part.quantity, part.unit)
        })
        .collect()
}

pub fn holds(stock: &Stock) -> String {
    stock
        .holds
        .iter()
        .map(|((part, job), quantity)| format!("{part:<20} {quantity:>5}  {job}\n"))
        .collect()
}

pub fn history(journal: &[Entry]) -> String {
    journal.iter().map(|entry| format!("{entry}\n")).collect()
}
