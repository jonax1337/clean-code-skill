mod common;

use common::Workshop;

#[test]
fn the_help_lists_the_command() {
    let help = Workshop::new().run("help");
    assert!(help.lines().any(|line| line.trim_start().starts_with("merge ")), "{help}");
}
