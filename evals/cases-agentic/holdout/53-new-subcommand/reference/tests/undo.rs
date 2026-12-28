mod common;

use common::Workshop;
use sparebox::Error;

#[test]
fn undo_goes_back_step_by_step() {
    let workshop = Workshop::new();
    let mut states = Vec::new();
    for line in [
        "add tube 10",
        "add tube 5",
        "hold tube 4 job-1",
        "hold tube 2 job-1",
        "take tube 3",
        "release tube job-1",
    ] {
        states.push((workshop.run("list"), workshop.run("holds")));
        workshop.run(line);
    }
    while let Some(state) = states.pop() {
        workshop.run("undo");
        assert_eq!((workshop.run("list"), workshop.run("holds")), state);
    }
    assert_eq!(workshop.try_run("undo"), Err(Error::NothingToUndo));
}

#[test]
fn undoing_a_merge_separates_stock_and_holds_again() {
    let workshop = Workshop::new();
    for line in [
        "add tubes 10",
        "add tube 5",
        "hold tubes 4 job-1",
        "hold tubes 1 job-2",
        "hold tube 2 job-1",
    ] {
        workshop.run(line);
    }
    let before = (workshop.run("list"), workshop.run("holds"));
    workshop.run("merge tubes tube");
    workshop.run("release tube job-1");
    workshop.run("undo");
    assert_eq!(workshop.run("undo"), "undone: merged 10 pcs of tubes into tube\n");
    assert_eq!((workshop.run("list"), workshop.run("holds")), before);
}

#[test]
fn history_shows_what_was_not_undone() {
    let workshop = Workshop::new();
    workshop.run("add tube 10");
    workshop.run("hold tube 4 job-1");
    workshop.run("take tube 1");
    assert_eq!(workshop.run("undo"), "undone: took 1 pcs of tube\n");
    assert_eq!(
        workshop.run("history"),
        "added 10 pcs of tube\nheld 4 pcs of tube for job-1\n"
    );
}
