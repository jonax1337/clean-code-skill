mod common;

use common::Workshop;

const STOCK: [&str; 3] = ["add tubes 5", "add tube 2", "hold tubes 2 job-1"];

#[test]
fn a_dry_run_changes_nothing() {
    let workshop = Workshop::after(&STOCK);
    let before = workshop.data();
    let output = workshop.run("--dry-run merge tubes tube");
    assert!(output.starts_with("dry run: "), "{output}");
    assert_eq!(workshop.data(), before);
}

#[test]
fn the_merge_is_one_line_in_the_history() {
    let workshop = Workshop::after(&STOCK);
    let before = workshop.run("history");
    workshop.run("merge tubes tube");
    let after = workshop.run("history");
    let added: Vec<&str> = after.strip_prefix(&before).expect("earlier history is kept").lines().collect();
    assert_eq!(added.len(), 1, "{added:?}");
    let words: Vec<&str> = added[0].split(|c: char| !c.is_alphanumeric()).collect();
    assert!(words.contains(&"tubes") && words.contains(&"tube"), "{added:?}");
}

#[test]
fn the_command_reports_what_it_did() {
    let output = Workshop::after(&STOCK).run("merge tubes tube");
    assert!(output.contains("tubes") && output.ends_with('\n'), "{output:?}");
}
