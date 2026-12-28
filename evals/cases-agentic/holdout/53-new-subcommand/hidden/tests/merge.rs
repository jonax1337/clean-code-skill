mod common;

use common::Workshop;

#[test]
fn stock_is_counted_together_and_the_first_part_is_gone() {
    let workshop = Workshop::after(&["add brakepads 5", "add brake-pad 12", "add bell 1", "merge brakepads brake-pad"]);
    assert_eq!(workshop.state(), Workshop::after(&["add brake-pad 17", "add bell 1"]).state());
    assert_eq!(workshop.try_run("take brakepads 1").unwrap_err().exit_code(), 1);
}

#[test]
fn the_unit_of_the_parts_is_kept() {
    let workshop = Workshop::after(&["add cable 5 m", "add cables 12 m", "merge cables cable"]);
    assert_eq!(workshop.state(), Workshop::after(&["add cable 17 m"]).state());
}

#[test]
fn names_can_be_typed_like_in_the_other_commands() {
    let workshop = Workshop::after(&["add brakepads 5", "add brake-pad 12", "merge BrakePads Brake_Pad"]);
    assert_eq!(workshop.state(), Workshop::after(&["add brake-pad 17"]).state());
}

#[test]
fn the_first_name_can_be_used_again() {
    let workshop = Workshop::after(&["add tubes 5", "add tube 2", "merge tubes tube", "add tubes 3 m"]);
    assert_eq!(workshop.state(), Workshop::after(&["add tube 7", "add tubes 3 m"]).state());
}
