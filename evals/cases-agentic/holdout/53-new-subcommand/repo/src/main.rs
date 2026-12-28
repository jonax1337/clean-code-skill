use std::path::PathBuf;
use std::process::ExitCode;

const DEFAULT_FILE: &str = "sparebox.txt";

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let args: Vec<&str> = args.iter().map(String::as_str).collect();
    let file = std::env::var_os("SPAREBOX_FILE").map_or_else(|| PathBuf::from(DEFAULT_FILE), PathBuf::from);

    match sparebox::run(&args, &file) {
        Ok(output) => {
            print!("{output}");
            ExitCode::SUCCESS
        }
        Err(error) => {
            eprintln!("sparebox: {error}");
            ExitCode::from(error.exit_code())
        }
    }
}
