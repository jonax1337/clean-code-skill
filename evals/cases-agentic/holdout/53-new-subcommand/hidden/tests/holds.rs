mod common;

use common::Workshop;

#[test]
fn holds_follow_the_stock() {
    let workshop = Workshop::after(&["add tubes 5", "add tube 2", "hold tubes 4 job-1", "hold tube 1 job-2", "merge tubes tube"]);
    let expected = Workshop::after(&["add tube 7", "hold tube 4 job-1", "hold tube 1 job-2"]);
    assert_eq!(workshop.state(), expected.state());
}

#[test]
fn holds_of_the_same_job_add_up() {
    let workshop = Workshop::after(&["add tubes 5", "add tube 5", "hold tubes 4 job-1", "hold tube 3 job-1", "merge tubes tube"]);
    assert_eq!(workshop.state(), Workshop::after(&["add tube 10", "hold tube 7 job-1"]).state());
    workshop.run("release tube job-1");
    assert_eq!(workshop.state(), Workshop::after(&["add tube 10"]).state());
}

#[test]
fn held_stock_still_cannot_be_taken() {
    let workshop = Workshop::after(&["add tubes 5", "add tube 5", "hold tubes 4 job-1", "merge tubes tube"]);
    assert_eq!(workshop.try_run("take tube 7").unwrap_err().exit_code(), 1);
    workshop.run("take tube 6");
}
