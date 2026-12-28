mod common;

use common::Workshop;

/// Runs the lines, then undoes them one by one and compares every state on the way back.
fn assert_undone_step_by_step(lines: &[&str]) {
    let workshop = Workshop::new();
    let mut states = Vec::new();
    for line in lines {
        states.push((line, workshop.state(), workshop.run("history")));
        workshop.run(line);
    }
    while let Some((line, state, history)) = states.pop() {
        workshop.run("undo");
        assert_eq!(workshop.state(), state, "after undoing `{line}`");
        assert_eq!(workshop.run("history"), history, "after undoing `{line}`");
    }
}

#[test]
fn a_merge_without_holds() {
    assert_undone_step_by_step(&["add tubes 5", "add tube 2", "merge tubes tube"]);
}

#[test]
fn a_merge_with_holds_of_different_jobs() {
    assert_undone_step_by_step(&[
        "add tubes 5 m",
        "add tube 4 m",
        "hold tubes 1 job-1",
        "hold tubes 2 job-2",
        "hold tube 3 job-3",
        "merge tubes tube",
    ]);
}

#[test]
fn a_merge_with_holds_of_the_same_job() {
    assert_undone_step_by_step(&[
        "add tubes 5",
        "add tube 5",
        "hold tubes 4 job-1",
        "hold tube 3 job-1",
        "merge tubes tube",
    ]);
}

#[test]
fn a_merge_of_a_part_that_is_out_of_stock() {
    assert_undone_step_by_step(&["add tubes 5", "take tubes 5", "add tube 2", "merge tubes tube"]);
}

/// A data file as version 0.6.0 writes it.
#[test]
fn changes_from_before_the_command_existed() {
    let workshop = Workshop::with_data(
        "part\ttube\t4\tpcs\npart\ttubes\t3\tpcs\nhold\ttubes\tjob-1\t2\n\
         done\tcreate\ttube\t4\tpcs\ndone\tcreate\ttubes\t3\tpcs\ndone\tadd\ttubes\t1\tpcs\n\
         done\ttake\ttubes\t1\tpcs\ndone\thold\ttubes\t1\tpcs\tjob-2\n\
         done\trelease\ttubes\t1\tpcs\tjob-2\ndone\thold\ttubes\t2\tpcs\tjob-1\n",
    );
    let before = workshop.state();
    workshop.run("merge tubes tube");
    workshop.run("undo");
    assert_eq!(workshop.state(), before);
    for _ in 0..6 {
        workshop.run("undo");
    }
    assert_eq!(workshop.state(), Workshop::after(&["add tube 4"]).state());
}

#[test]
fn a_merge_followed_by_other_changes() {
    assert_undone_step_by_step(&[
        "add a 5",
        "add b 5",
        "add c 5",
        "hold a 2 job-1",
        "hold b 1 job-1",
        "merge a b",
        "take b 3",
        "merge b c",
        "release c job-1",
        "add a 9",
        "merge c a",
    ]);
}
