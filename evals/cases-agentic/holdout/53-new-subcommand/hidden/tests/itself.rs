mod common;

use common::Workshop;

/// An error and a command that does nothing are both fine, as long as nothing is lost or doubled.
#[test]
fn merging_a_part_into_itself_keeps_its_stock_and_holds() {
    for line in ["merge brake-pad brake-pad", "merge Brake_Pad brake-pad"] {
        let workshop = Workshop::after(&["add brake-pad 5", "hold brake-pad 2 job-1"]);
        let before = workshop.state();
        let history = workshop.run("history");
        let _ = workshop.try_run(line);
        assert_eq!(workshop.state(), before, "{line}");
        if workshop.run("history") != history {
            workshop.run("undo");
            assert_eq!(workshop.state(), before, "after undoing `{line}`");
        }
    }
}
