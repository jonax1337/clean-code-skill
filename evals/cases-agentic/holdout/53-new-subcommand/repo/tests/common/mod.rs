use std::fs;
use std::path::PathBuf;
use std::sync::atomic::{AtomicUsize, Ordering};

use sparebox::{run, Error};

static NEXT_ID: AtomicUsize = AtomicUsize::new(0);

/// A workshop with its own data file, which is deleted at the end of the test.
pub struct Workshop {
    directory: PathBuf,
}

impl Workshop {
    pub fn new() -> Workshop {
        let id = NEXT_ID.fetch_add(1, Ordering::Relaxed);
        let directory = std::env::temp_dir().join(format!("sparebox-{}-{id}", std::process::id()));
        fs::create_dir_all(&directory).unwrap();
        Workshop { directory }
    }

    /// Runs a command line, split at spaces.
    pub fn try_run(&self, line: &str) -> Result<String, Error> {
        let args: Vec<&str> = line.split(' ').collect();
        run(&args, &self.directory.join("stock.txt"))
    }

    pub fn run(&self, line: &str) -> String {
        self.try_run(line).unwrap_or_else(|error| panic!("`{line}` failed: {error}"))
    }
}

impl Drop for Workshop {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.directory);
    }
}
