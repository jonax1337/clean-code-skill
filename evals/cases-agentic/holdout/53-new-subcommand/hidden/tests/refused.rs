mod common;

use common::Workshop;

const STOCK: [&str; 4] = ["add tube 5", "hold tube 2 job-1", "add chain 3 m", "hold chain 1 job-1"];

fn assert_refused(line: &str, exit_code: u8) {
    let workshop = Workshop::after(&STOCK);
    let before = workshop.data();
    let result = workshop.try_run(line);
    assert_eq!(result.expect_err(line).exit_code(), exit_code, "{line}");
    assert_eq!(workshop.data(), before, "{line}");
}

#[test]
fn parts_in_different_units() {
    assert_refused("merge tube chain", 1);
    assert_refused("merge chain tube", 1);
}

#[test]
fn unknown_parts() {
    assert_refused("merge bell tube", 1);
    assert_refused("merge tube bell", 1);
}

#[test]
fn more_than_can_be_counted() {
    let workshop = Workshop::after(&["add tubes 4294967295", "add tube 1"]);
    let before = workshop.data();
    assert_eq!(workshop.try_run("merge tubes tube").expect_err("too much").exit_code(), 1);
    assert_eq!(workshop.data(), before);
}

#[test]
fn wrong_arguments() {
    for line in ["merge", "merge tube", "merge tube chain bell", "merge a/b tube"] {
        assert_refused(line, 2);
    }
}
