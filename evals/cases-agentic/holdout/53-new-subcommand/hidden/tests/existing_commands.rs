mod common;

use common::Workshop;
use sparebox::Error;

#[test]
fn added_stock_adds_up() {
    let workshop = Workshop::new();
    assert_eq!(workshop.run("add brake-pad 12"), "added 12 pcs of brake-pad\n");
    workshop.run("add Brake_Pad 3");
    workshop.run("add chain 5 m");
    assert_eq!(
        workshop.run("list"),
        "brake-pad               15 pcs\nchain                    5 m\n"
    );
}

#[test]
fn a_part_keeps_its_unit() {
    let workshop = Workshop::new();
    workshop.run("add chain 5 m");
    workshop.run("add chain 1");
    assert_eq!(
        workshop.try_run("add chain 5 pcs"),
        Err(Error::UnitMismatch {
            part: "chain".to_string(),
            unit: "m".to_string(),
            given: "pcs".to_string()
        })
    );
    assert_eq!(workshop.run("list"), "chain                    6 m\n");
}

#[test]
fn held_stock_cannot_be_taken() {
    let workshop = Workshop::new();
    workshop.run("add tube 10");
    assert_eq!(workshop.run("hold tube 7 job-1"), "held 7 pcs of tube for job-1\n");
    assert_eq!(
        workshop.try_run("take tube 4"),
        Err(Error::NotEnough { part: "tube".to_string(), free: 3, wanted: 4 })
    );
    workshop.run("take tube 3");
    assert_eq!(workshop.run("list"), "tube                     7 pcs  (7 held)\n");
}

#[test]
fn holds_of_a_job_add_up_until_it_releases_them() {
    let workshop = Workshop::new();
    workshop.run("add tube 10");
    workshop.run("hold tube 2 job-1");
    workshop.run("hold tube 1 job-2");
    workshop.run("hold tube 3 job-1");
    assert_eq!(
        workshop.run("holds"),
        "tube                     5  job-1\ntube                     1  job-2\n"
    );
    assert_eq!(workshop.run("release tube job-1"), "released 5 pcs of tube from job-1\n");
    assert_eq!(workshop.run("holds"), "tube                     1  job-2\n");
}

#[test]
fn unknown_parts_and_holds_are_reported() {
    let workshop = Workshop::new();
    assert_eq!(workshop.try_run("take bell 1"), Err(Error::UnknownPart("bell".to_string())));
    workshop.run("add bell 1");
    assert_eq!(
        workshop.try_run("release bell job-9"),
        Err(Error::NoHold { part: "bell".to_string(), job: "job-9".to_string() })
    );
}

#[test]
fn a_dry_run_changes_nothing() {
    let workshop = Workshop::new();
    workshop.run("add tube 10");
    assert_eq!(workshop.run("--dry-run take tube 4"), "dry run: took 4 pcs of tube\n");
    assert_eq!(workshop.run("--dry-run undo"), "dry run: undone: added 10 pcs of tube\n");
    assert_eq!(workshop.run("list"), "tube                    10 pcs\n");
    assert_eq!(workshop.run("history"), "added 10 pcs of tube\n");
}

#[test]
fn mistyped_commands_exit_with_2_and_impossible_ones_with_1() {
    let workshop = Workshop::new();
    for line in ["paint frame", "add tube", "add tube 0", "list all", "--force list", "add a/b 1"] {
        assert_eq!(workshop.try_run(line).unwrap_err().exit_code(), 2, "{line}");
    }
    for line in ["take tube 1", "undo"] {
        assert_eq!(workshop.try_run(line).unwrap_err().exit_code(), 1, "{line}");
    }
}

#[test]
fn help_lists_every_command() {
    let help = Workshop::new().run("help");
    for command in ["add", "take", "hold", "release", "list", "holds", "history", "undo", "help"] {
        assert!(help.contains(&format!("\n  {command} ")), "help does not list {command}");
    }
}
