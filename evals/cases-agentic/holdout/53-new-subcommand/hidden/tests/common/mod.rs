// Shared by several test binaries, none of which uses everything.
#![allow(dead_code)]

use std::fs;
use std::path::PathBuf;
use std::sync::atomic::{AtomicUsize, Ordering};

use sparebox::{run, Error};

static NEXT_ID: AtomicUsize = AtomicUsize::new(0);

pub struct Workshop {
    directory: PathBuf,
}

impl Workshop {
    pub fn new() -> Workshop {
        let id = NEXT_ID.fetch_add(1, Ordering::Relaxed);
        let directory = std::env::temp_dir().join(format!("sparebox-hidden-{}-{id}", std::process::id()));
        fs::create_dir_all(&directory).unwrap();
        Workshop { directory }
    }

    pub fn after(lines: &[&str]) -> Workshop {
        let workshop = Workshop::new();
        for line in lines {
            workshop.run(line);
        }
        workshop
    }

    /// A workshop that already has a data file.
    pub fn with_data(text: &str) -> Workshop {
        let workshop = Workshop::new();
        fs::write(workshop.directory.join("stock.txt"), text).unwrap();
        workshop
    }

    pub fn try_run(&self, line: &str) -> Result<String, Error> {
        let args: Vec<&str> = line.split(' ').collect();
        run(&args, &self.directory.join("stock.txt"))
    }

    pub fn run(&self, line: &str) -> String {
        self.try_run(line).unwrap_or_else(|error| panic!("`{line}` failed: {error}"))
    }

    /// What the workshop looks like through the existing read-only commands.
    pub fn state(&self) -> (String, String) {
        (self.run("list"), self.run("holds"))
    }

    pub fn data(&self) -> String {
        fs::read_to_string(self.directory.join("stock.txt")).unwrap()
    }
}

impl Drop for Workshop {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.directory);
    }
}
