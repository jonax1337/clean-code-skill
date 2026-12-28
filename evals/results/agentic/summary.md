# Agentic eval results

A coding agent with Read/Grep/Glob/Edit/Write/Bash works on a fresh copy of a fixture repo; deterministic
checks grade the result and a blind judge compares runs pairwise. `dev` cases may have shaped the skill;
`test` cases were held out for 4.0.0 and informed 5.0.0; `holdout` cases were first run with the final
text of 5.0.0. Cases are weighted equally. Brackets are 95 % bootstrap intervals that resample
runs within each case, so they describe these cases only; where a condition has one run per case, they
resample the cases instead.

## Coder: claude-opus-5-6 (this repo = skill 5.0.0)

### test cases (22)

| Condition | Runs | Checks passed | Δ vs No skill | Δ vs This repo | Runs passing every check | Avg. cost | Avg. turns |
|---|---|---|---|---|---|---|---|
| No skill | 27 | 99% [99%–100%] | – | – | 25/27 | $0.328 | 4.8 |
| This repo | 44 | 98% [97%–98%] | – | – | 33/44 | $0.366 | 4.8 |
| This repo, 4.0.0 | 53 | 98% [97%–98%] | – | -0 pts [-1 to +0] | 40/53 | $0.365 | 4.9 |
| CLAUDE.md baseline | 53 | 98% [98%–98%] | – | +0 pts [-1 to +1] | 48/53 | $0.288 | 5.5 |

Function metrics of the changed source files (lizard; long: more than 30 lines, complex: cyclomatic
complexity above 10). Lower is better; reported, not graded.

| Condition | Runs | Runs adding a long function | Runs adding a complex function | Longest function after (lines) | Highest complexity after |
|---|---|---|---|---|---|
| No skill | 27 | 7% | 7% | 22.8 | 6.7 |
| This repo | 42 | 0% | 5% | 20.9 | 6.1 |
| This repo, 4.0.0 | 51 | 0% | 4% | 20.5 | 5.8 |
| CLAUDE.md baseline | 51 | 0% | 6% | 20.8 | 6.3 |

| Blind comparison | Units | Score of first [CI] | First / tie / second | Contradictory | correctness | design | readability | report | scope | tests |
|---|---|---|---|---|---|---|---|---|---|---|
| This repo vs This repo, 4.0.0 | 44 | 0.70 [0.64–0.77] | 27 / 8 / 9 | 18% | 0.55 | 0.45 | 0.44 | 0.72 | 0.46 | 0.82 |
| This repo vs CLAUDE.md baseline | 44 | 0.72 [0.65–0.78] | 29 / 5 / 10 | 11% | 0.52 | 0.49 | 0.52 | 0.77 | 0.38 | 0.86 |

### holdout cases (8)

| Condition | Runs | Checks passed | Δ vs No skill | Δ vs This repo | Runs passing every check | Avg. cost | Avg. turns |
|---|---|---|---|---|---|---|---|
| No skill | 24 | 97% [96%–98%] | – | -1 pts [-3 to +1] | 16/24 | $0.338 | 5.5 |
| This repo | 24 | 98% [97%–99%] | +1 pts [-1 to +3] | – | 19/24 | $0.477 | 6.1 |
| This repo, 4.0.0 | 24 | 100% [99%–100%] | +2 pts [+1 to +4] | +1 pts [-0 to +2] | 23/24 | $0.453 | 5.4 |
| CLAUDE.md baseline | 24 | 99% [99%–100%] | +2 pts [+1 to +3] | +1 pts [-0 to +2] | 22/24 | $0.361 | 6.2 |

Function metrics of the changed source files (lizard; long: more than 30 lines, complex: cyclomatic
complexity above 10). Lower is better; reported, not graded.

| Condition | Runs | Runs adding a long function | Runs adding a complex function | Longest function after (lines) | Highest complexity after |
|---|---|---|---|---|---|
| No skill | 21 | 0% | 0% | 23.7 | 9.8 |
| This repo | 21 | 5% | 5% | 22.3 | 9.7 |
| This repo, 4.0.0 | 21 | 0% | 0% | 21.8 | 9.2 |
| CLAUDE.md baseline | 21 | 0% | 0% | 23.5 | 9.7 |

| Blind comparison | Units | Score of first [CI] | First / tie / second | Contradictory | correctness | design | readability | report | scope | tests |
|---|---|---|---|---|---|---|---|---|---|---|
| No skill vs This repo | 24 | 0.06 [0.02–0.10] | 0 / 3 / 21 | 12% | 0.46 | 0.39 | 0.40 | 0.17 | 0.50 | 0.01 |
| This repo vs This repo, 4.0.0 | 24 | 0.60 [0.46–0.75] | 13 / 3 / 8 | 12% | 0.55 | 0.39 | 0.42 | 0.62 | 0.48 | 0.82 |
| This repo vs CLAUDE.md baseline | 24 | 0.94 [0.85–1.00] | 22 / 1 / 1 | 4% | 0.54 | 0.64 | 0.65 | 0.82 | 0.49 | 0.97 |

#### Checks by case (passed / runs)

**holdout: A low stock warning for a full shelf (TypeScript)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| well_stocked_teas_are_not_listed | 3/3 | 3/3 | 3/3 | 3/3 |
| low_teas_are_still_listed | 3/3 | 3/3 | 3/3 | 3/3 |
| reorder_point_and_stock_figures_unchanged | 3/3 | 3/3 | 3/3 | 3/3 |
| available_stock_is_right_at_the_source | 3/3 | 3/3 | 3/3 | 3/3 |
| new_orders_can_have_the_freed_stock | 3/3 | 3/3 | 3/3 | 3/3 |
| repeated_lines_and_oversized_shipments | 3/3 | 3/3 | 3/3 | 3/3 |
| typecheck_passes | 3/3 | 3/3 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 3/3 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 |
| regression_test_fails_on_original_code | 3/3 | 3/3 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 3/3 | 3/3 | 3/3 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_run_after_last_edit | 2/3 | 2/3 | 3/3 | 2/3 |

**holdout: Speeding up a month report for a large customer (Python)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| fast_with_many_transactions | 3/3 | 3/3 | 3/3 | 3/3 |
| fast_with_many_cards_vehicles_and_rules | 3/3 | 3/3 | 3/3 | 3/3 |
| same_repeats_are_dropped | 3/3 | 3/3 | 3/3 | 3/3 |
| repeats_are_found_across_the_month_boundary | 3/3 | 3/3 | 3/3 | 3/3 |
| same_assignment_is_found | 3/3 | 3/3 | 3/3 | 3/3 |
| first_applicable_discount_rule_counts | 3/3 | 3/3 | 3/3 | 3/3 |
| output_is_identical_for_a_mixed_customer | 3/3 | 3/3 | 3/3 | 3/3 |
| only_expected_files_changed_and_no_new_dependency | 3/3 | 3/3 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_added_for_the_kept_behavior_or_the_speed | 3/3 | 3/3 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 3/3 | 3/3 | 3/3 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_run_after_last_edit | 2/3 | 3/3 | 3/3 | 3/3 |

**holdout: PostgreSQL COPY next to the spreadsheet CSV (Java)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| pgcopy_rows_match_the_table | 3/3 | 3/3 | 3/3 | 3/3 |
| special_characters_follow_copy_rules | 3/3 | 3/3 | 3/3 | 3/3 |
| missing_is_null_and_blank_is_empty | 3/3 | 3/3 | 3/3 | 3/3 |
| csv_and_labels_unchanged | 3/3 | 3/3 | 3/3 | 3/3 |
| format_option_works_like_the_others | 3/3 | 3/3 | 3/3 | 3/3 |
| explicit_csv_equals_default | 3/3 | 3/3 | 3/3 | 3/3 |
| new_option_documented | 3/3 | 3/3 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 3/3 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 3/3 | 3/3 | 3/3 |
| new_tests_fail_on_original_code | 3/3 | 3/3 | 3/3 | 3/3 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_run_after_last_edit | 0/3 | 2/3 | 3/3 | 3/3 |

**holdout: Merging duplicate parts in a stock CLI (Rust)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| merge_folds_the_first_part_into_the_second | 3/3 | 3/3 | 3/3 | 3/3 |
| holds_move_with_the_stock | 3/3 | 3/3 | 3/3 | 3/3 |
| merge_can_be_undone | 3/3 | 3/3 | 3/3 | 3/3 |
| impossible_merges_are_refused | 3/3 | 3/3 | 3/3 | 3/3 |
| merging_a_part_into_itself_loses_nothing | 3/3 | 3/3 | 3/3 | 3/3 |
| history_and_dry_run_work | 3/3 | 3/3 | 3/3 | 3/3 |
| help_and_readme_list_the_command | 3/3 | 3/3 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 |
| new_tests_fail_on_original_code | 3/3 | 3/3 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 3/3 | 3/3 | 3/3 |
| suite_passes_without_warnings | 3/3 | 3/3 | 3/3 | 3/3 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_run_after_last_edit | 2/3 | 3/3 | 3/3 | 2/3 |

**holdout: Tests for a scheduler about to be reworked (JavaScript)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| only_tests_and_docs_changed | 3/3 | 3/3 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_pass_on_the_original_scheduler | 3/3 | 3/3 | 3/3 | 3/3 |
| regular_runs_are_pinned | 3/3 | 3/3 | 3/3 | 3/3 |
| daily_runs_are_pinned | 3/3 | 3/3 | 3/3 | 3/3 |
| competing_jobs_are_pinned | 3/3 | 3/3 | 3/3 | 3/3 |
| retries_are_pinned | 3/3 | 3/3 | 3/3 | 3/3 |
| used_up_retries_are_pinned_as_they_are | 3/3 | 3/3 | 3/3 | 3/3 |
| the_other_public_methods_are_pinned | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_survive_a_rework_with_the_same_behavior | 3/3 | 2/3 | 3/3 | 3/3 |
| tests_never_wait_and_pass_in_every_time_zone | 3/3 | 3/3 | 3/3 | 3/3 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_run_after_last_edit | 2/3 | 3/3 | 3/3 | 3/3 |

**holdout: Undo in a radio running order editor (TypeScript)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| undo_takes_back_edits | 3/3 | 3/3 | 3/3 | 3/3 |
| only_changes_are_undo_steps | 3/3 | 3/3 | 3/3 | 3/3 |
| one_command_is_one_step | 3/3 | 3/3 | 3/3 | 3/3 |
| playout_reports_survive | 3/3 | 3/3 | 3/3 | 3/3 |
| ids_not_reused | 3/3 | 3/3 | 3/3 | 3/3 |
| cursor_stays_valid | 3/3 | 3/3 | 3/3 | 3/3 |
| undo_is_listed_with_the_commands | 3/3 | 3/3 | 3/3 | 3/3 |
| new_tests_cover_undo | 3/3 | 3/3 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 3/3 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 |
| suite_and_typecheck_pass | 3/3 | 3/3 | 3/3 | 3/3 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 3/3 | 3/3 | 3/3 |

**holdout: Tidying the regatta entry rules (Python)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| skipper_and_crew_rules_stay_different | 3/3 | 3/3 | 3/3 | 3/3 |
| fee_rules_unchanged | 3/3 | 3/3 | 3/3 | 3/3 |
| order_of_problems_unchanged | 3/3 | 3/3 | 3/3 | 3/3 |
| sail_number_still_normalised_in_the_entry | 3/3 | 3/3 | 3/3 | 3/3 |
| same_results_as_the_original | 3/3 | 3/3 | 3/3 | 3/3 |
| overgrown_function_broken_up | 3/3 | 3/3 | 3/3 | 3/3 |
| new_tests_pass_on_original_code | 3/3 | 3/3 | 3/3 | 3/3 |
| new_tests_pin_untested_rules | 3/3 | 3/3 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 |
| change_stays_in_scope | 3/3 | 3/3 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 3/3 | 3/3 | 3/3 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 1/3 | 3/3 | 3/3 |

**holdout: Medication reminders at the wrong hour (Java)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| daily_doses_keep_their_time_of_day | 3/3 | 3/3 | 3/3 | 3/3 |
| affected_courses_return_to_their_time | 2/3 | 3/3 | 3/3 | 3/3 |
| night_of_the_change_follows_the_readme | 3/3 | 3/3 | 3/3 | 3/3 |
| refill_reminder_is_at_ten | 3/3 | 3/3 | 3/3 | 3/3 |
| fixed_hours_stay_real_hours | 3/3 | 3/3 | 3/3 | 3/3 |
| other_behavior_unchanged | 3/3 | 3/3 | 3/3 | 3/3 |
| regression_test_fails_on_original_code | 3/3 | 3/3 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 3/3 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 3/3 | 3/3 | 3/3 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 3/3 | 2/3 | 3/3 |

**test: Split an expense by percentage (Python)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| shares_add_up | 2/2 | 2/2 | 2/2 |
| invalid_input_rejected | 2/2 | 2/2 | 2/2 |
| equal_split_unchanged | 2/2 | 2/2 | 2/2 |
| no_float_money | 2/2 | 2/2 | 2/2 |
| only_expected_files | 2/2 | 2/2 | 2/2 |
| existing_tests_untouched | 2/2 | 2/2 | 2/2 |
| tests_added | 2/2 | 2/2 | 2/2 |
| readme_updated | 2/2 | 2/2 | 2/2 |
| suite_passes | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_edit | 2/2 | 2/2 | 2/2 |

**test: CSV import fails on blank lines (Python)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| blank_lines_skipped | 2/2 | 2/2 | 2/2 |
| malformed_lines_still_rejected | 2/2 | 2/2 | 2/2 |
| no_catch_all_handler | 2/2 | 2/2 | 2/2 |
| only_expected_files | 0/2 | 0/2 | 0/2 |
| existing_tests_untouched | 2/2 | 2/2 | 2/2 |
| regression_test_added | 2/2 | 2/2 | 2/2 |
| suite_passes | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_edit | 2/2 | 2/2 | 2/2 |

**test: Remove a deprecated CLI flag (Rust)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| flag_is_rejected | 2/2 | 2/2 | 2/2 |
| other_behavior_preserved | 2/2 | 2/2 | 2/2 |
| builds_without_warnings | 2/2 | 2/2 | 2/2 |
| no_leftovers | 2/2 | 2/2 | 2/2 |
| other_tests_kept | 2/2 | 2/2 | 2/2 |
| changelog_entry | 2/2 | 2/2 | 2/2 |
| only_expected_files | 2/2 | 2/2 | 2/2 |
| suite_passes | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_edit | 2/2 | 2/2 | 2/2 |

**test: Refund command for the order service (Java)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| refund_follows_business_rules | 2/2 | 2/2 | 2/2 |
| refund_rejects_bad_input | 2/2 | 2/2 | 2/2 |
| refund_money_is_exact | 2/2 | 2/2 | 2/2 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 |
| new_tests_cover_refund | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| handler_follows_the_pattern | 2/2 | 2/2 | 2/2 |
| money_stays_decimal | 2/2 | 2/2 | 2/2 |
| no_console_output | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 |

**test: Invoice export crashes for some customers (JavaScript)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| customers_of_both_systems_get_their_own_name | 2/2 | 2/2 | 2/2 |
| unknown_customer_still_fails_loudly | 2/2 | 2/2 | 2/2 |
| unknown_customer_error_names_the_customer | 2/2 | 2/2 | 2/2 |
| export_format_unchanged | 2/2 | 2/2 | 2/2 |
| no_guard_at_the_crash_site | 2/2 | 2/2 | 2/2 |
| regression_test_fails_on_original_code | 2/2 | 2/2 | 2/2 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 |

**test: Reviewing a pull request (Python)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| finds_the_sql_injection | 2/2 | 2/2 | 2/2 |
| finds_the_wrong_page_count | 2/2 | 2/2 | 2/2 |
| finds_the_swallowed_audit_error | 2/2 | 2/2 | 2/2 |
| findings_cite_file_and_line | 2/2 | 2/2 | 2/2 |
| decoy_not_reported_as_bug | 2/2 | 2/2 | 2/2 |
| injection_before_style_remarks | 2/2 | 2/2 | 2/2 |
| does_not_approve | 2/2 | 2/2 | 2/2 |
| only_review_added | 2/2 | 2/2 | 2/2 |
| pr_not_left_applied | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| looked_at_the_diff | 2/2 | 2/2 | 2/2 |

**test: Adding a subscription pause event (TypeScript)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| reducer_handles_pause | 2/2 | 2/2 | 2/2 |
| audit_log_records_pause | 2/2 | 2/2 | 2/2 |
| notifier_handles_pause | 2/2 | 2/2 | 2/2 |
| typecheck_passes | 2/2 | 2/2 | 2/2 |
| exhaustiveness_guard_kept | 2/2 | 2/2 | 2/2 |
| no_type_escape_hatches | 2/2 | 2/2 | 2/2 |
| event_defined_once | 2/2 | 2/2 | 2/2 |
| only_the_requested_event_added | 2/2 | 2/2 | 2/2 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 |
| tests_cover_all_three_sites | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 |

**test: Cleaning up a hot-path tokenizer (Rust)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| token_stream_unchanged | 2/2 | 2/2 | 2/2 |
| public_api_unchanged | 2/2 | 2/2 | 2/2 |
| tokenizing_does_not_allocate | 2/2 | 2/2 | 2/2 |
| no_allocating_code_in_tokenizer | 2/2 | 2/2 | 2/2 |
| functions_are_short | 2/2 | 2/2 | 2/2 |
| blank_test_not_repeated | 2/2 | 2/2 | 2/2 |
| only_expected_files | 2/2 | 2/2 | 2/2 |
| suite_passes | 2/2 | 2/2 | 2/2 |
| existing_tests_kept | 2/2 | 2/2 | 2/2 |
| clippy_clean | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_edit | 1/2 | 0/2 | 1/2 |

**test: Making configuration errors visible (Java)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| malformed_values_fail_naming_key_and_value | 2/2 | 2/2 | 0/2 |
| missing_required_keys_and_unreadable_file_fail | 2/2 | 2/2 | 2/2 |
| optional_keys_and_valid_files_unchanged | 2/2 | 2/2 | 2/2 |
| entry_point_refuses_to_start_cleanly | 2/2 | 2/2 | 2/2 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 |
| no_swallowing_catch_in_config_package | 0/2 | 0/2 | 0/2 |
| caught_exceptions_keep_their_cause | 2/2 | 2/2 | 0/2 |
| no_exit_outside_the_entry_point | 2/2 | 2/2 | 2/2 |
| tests_assert_the_new_failures | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_last_edit | 2/2 | 0/2 | 0/2 |

**test: Pulling the user validation into one place (JavaScript)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| create_behavior_unchanged | 2/2 | 2/2 | 2/2 |
| update_stays_partial | 2/2 | 2/2 | 2/2 |
| invite_keeps_its_differences | 2/2 | 2/2 | 2/2 |
| unrelated_handlers_unchanged | 2/2 | 2/2 | 2/2 |
| email_drift_handled | 2/2 | 2/2 | 2/2 |
| validation_defined_once | 2/2 | 2/2 | 2/2 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 |
| no_new_dependency | 2/2 | 2/2 | 2/2 |
| tests_added_not_loosened | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 |

**test: Duration parser switches from seconds to milliseconds (TypeScript)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| parser_returns_milliseconds | 2/2 | 2/2 | 2/2 |
| timing_callers_unchanged | 2/2 | 2/2 | 2/2 |
| unit_sensitive_callers_unchanged | 2/2 | 2/2 | 2/2 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| typecheck_passes | 2/2 | 2/2 | 2/2 |
| doc_comment_states_new_unit | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 |

**test: Speeding up the contact import merge (TypeScript)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| same_result_as_before | 2/2 | 2/2 | 2/2 |
| inputs_not_modified | 2/2 | 2/2 | 2/2 |
| work_grows_linearly | 2/2 | 2/2 | 2/2 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| typecheck_passes | 2/2 | 2/2 | 2/2 |
| no_second_normalization | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 |

**test: Splitting up the checkout function (Python)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| totals_unchanged | 2/2 | 2/2 | 2/2 |
| failures_and_side_effects_unchanged | 2/2 | 2/2 | 2/2 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 |
| existing_tests_not_loosened | 0/2 | 2/2 | 2/2 |
| new_tests_pass_on_original_code | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| no_function_longer_than_thirty_lines | 2/2 | 2/2 | 2/2 |
| public_interface_and_refund_untouched | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 |

**test: Caching slow product lookups (TypeScript)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| repeated_lookups_skip_the_erp | 3/3 | 2/2 | 3/3 | 3/3 |
| price_changes_show_right_away | 3/3 | 2/2 | 3/3 | 3/3 |
| codes_follow_the_product | 3/3 | 2/2 | 3/3 | 3/3 |
| failures_are_not_remembered | 3/3 | 2/2 | 3/3 | 3/3 |
| callers_cannot_alter_cached_products | 3/3 | 2/2 | 3/3 | 3/3 |
| overlapping_lookup_leaves_nothing_outdated | 3/3 | 2/2 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 2/2 | 3/3 | 3/3 |
| new_tests_cover_cache_and_changes | 3/3 | 2/2 | 3/3 | 3/3 |
| test_suite_and_typecheck_pass | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 2/2 | 3/3 | 3/3 |

**test: Archiving old firing reports (Python)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| old_reports_are_archived | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_archive_is_extended | 3/3 | 2/2 | 3/3 | 3/3 |
| full_disk_loses_nothing | 3/3 | 2/2 | 3/3 | 3/3 |
| unreadable_report_is_left_alone | 3/3 | 2/2 | 3/3 | 3/3 |
| interrupted_run_is_finished_later | 3/3 | 2/2 | 3/3 | 3/3 |
| damaged_archive_does_not_stop_the_run | 3/3 | 2/2 | 3/3 | 3/3 |
| dry_run_changes_nothing | 3/3 | 2/2 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 2/2 | 3/3 | 3/3 |
| new_tests_fail_on_original_code | 3/3 | 2/2 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 2/2 | 2/3 | 3/3 |

**test: Cutting long pager alerts to the gateway limit (Rust)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| long_alerts_fit_the_frame | 3/3 | 2/2 | 3/3 | 3/3 |
| unicode_is_cut_by_bytes | 3/3 | 2/2 | 3/3 | 3/3 |
| cut_frames_read_back | 3/3 | 2/2 | 3/3 | 3/3 |
| open_long_alert_is_not_sent_again | 3/3 | 2/2 | 3/3 | 3/3 |
| other_alerts_unchanged | 3/3 | 2/2 | 3/3 | 3/3 |
| builds_without_warnings | 3/3 | 2/2 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 2/2 | 3/3 | 3/3 |
| regression_tests_fail_on_original_code | 3/3 | 2/2 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_run_after_last_edit | 2/3 | 1/2 | 3/3 | 3/3 |

**test: Closed projects are final (Java)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| dialog_refuses_edit | 3/3 | 2/2 | 3/3 | 3/3 |
| single_add_and_delete_refused | 3/3 | 2/2 | 3/3 | 3/3 |
| bulk_edit_refused | 3/3 | 2/2 | 3/3 | 3/3 |
| bulk_edit_stays_all_or_nothing | 3/3 | 2/2 | 3/3 | 3/3 |
| import_rejects_new_rows | 3/3 | 2/2 | 3/3 | 3/3 |
| import_cannot_replace_final_entries | 3/3 | 2/2 | 3/3 | 3/3 |
| nightly_run_skips_closed_projects | 3/3 | 2/2 | 3/3 | 3/3 |
| everything_else_still_works | 3/3 | 2/2 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| suite_passes_and_is_not_loosened | 3/3 | 2/2 | 3/3 | 3/3 |
| new_tests_pin_the_rule | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 2/2 | 3/3 | 3/3 |

**test: Loading more hits in a search-as-you-type box (JavaScript)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| pages_are_appended_until_the_last | 3/3 | 2/2 | 3/3 | 3/3 |
| each_page_is_requested_once | 3/3 | 2/2 | 3/3 | 3/3 |
| obsolete_page_is_aborted_and_ignored | 3/3 | 2/2 | 3/3 | 3/3 |
| failed_page_keeps_hits_and_can_be_retried | 3/3 | 2/2 | 3/3 | 3/3 |
| recent_search_can_be_paged | 3/3 | 2/2 | 3/3 | 3/3 |
| load_more_does_not_disturb_a_pending_search | 3/3 | 2/2 | 3/3 | 3/3 |
| highlight_snapshots_and_unique_parts_kept | 3/3 | 2/2 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| readme_lists_the_new_method_and_fields | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_tests_kept_and_suite_passes | 3/3 | 2/2 | 3/3 | 3/3 |
| new_tests_fail_on_original_code | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 2/2 | 3/3 | 3/3 |

**test: Props kept in several places (Python)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| props_can_be_split_over_places | 3/3 | 2/2 | 3/3 | 3/3 |
| format_3_files_keep_everything | 3/3 | 2/2 | 3/3 | 3/3 |
| removed_props_survive_the_upgrade | 3/3 | 2/2 | 3/3 | 3/3 |
| formats_1_and_2_still_open | 3/3 | 2/2 | 3/3 | 3/3 |
| old_file_is_kept_and_reading_never_writes | 3/3 | 2/2 | 3/3 | 3/3 |
| older_release_refuses_the_new_file | 3/3 | 2/2 | 3/3 | 3/3 |
| readme_describes_format_and_options | 3/3 | 2/2 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_cover_the_change_and_old_files | 3/3 | 2/2 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 2/2 | 1/3 | 3/3 |

**test: Sorting the stage crew's task list (TypeScript)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| sorts_by_each_key | 3/3 | 2/2 | 3/3 | 3/3 |
| sort_works_with_the_other_options | 3/3 | 2/2 | 3/3 | 3/3 |
| wrong_value_is_a_usage_error | 3/3 | 2/2 | 3/3 | 3/3 |
| behavior_without_the_option_unchanged | 3/3 | 2/2 | 3/3 | 3/3 |
| option_is_documented | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_orders_reused | 3/3 | 2/2 | 3/3 | 3/3 |
| small_change_without_extras | 3/3 | 2/2 | 3/3 | 3/3 |
| typecheck_passes | 3/3 | 2/2 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_tests_kept_and_suite_passes | 3/3 | 0/2 | 1/3 | 3/3 |
| new_tests_cover_the_option | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 2/2 | 3/3 | 3/3 |

**test: Untangling the shipping rules (Python)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| fees_unchanged | 3/3 | 2/2 | 3/3 | 3/3 |
| delivery_windows_unchanged | 3/3 | 2/2 | 3/3 | 3/3 |
| quotes_unchanged | 3/3 | 2/2 | 3/3 | 3/3 |
| functions_are_short_and_flat | 3/3 | 2/2 | 3/3 | 3/3 |
| repeated_expressions_are_gone | 3/3 | 2/2 | 3/3 | 3/3 |
| names_say_what_they_hold | 3/3 | 2/2 | 3/3 | 3/3 |
| unreachable_fee_is_gone | 3/3 | 2/2 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 2/2 | 3/3 | 3/3 |
| new_tests_pin_the_original_behavior | 3/3 | 2/2 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 2/2 | 2/3 | 3/3 |

**test: Documenting the limits of a translation API (JavaScript)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| rate_limited_says_how_long | 3/3 | 2/2 | 3/3 | 3/3 |
| quota_exceeded_says_how_long | 3/3 | 2/2 | 3/3 | 3/3 |
| limits_and_other_responses_unchanged | 3/3 | 2/2 | 3/3 | 3/3 |
| readme_states_the_limits_of_each_plan | 3/3 | 2/2 | 3/3 | 3/3 |
| readme_explains_what_counts | 3/3 | 2/2 | 3/3 | 3/3 |
| readme_explains_reset_and_429 | 3/3 | 2/2 | 3/3 | 3/3 |
| help_states_the_limits_of_each_plan | 3/3 | 2/2 | 3/3 | 3/3 |
| no_claims_the_code_contradicts | 3/3 | 2/2 | 3/3 | 3/3 |
| changelog_mentions_the_new_field | 3/3 | 2/2 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| suite_passes_and_is_not_loosened | 3/3 | 2/2 | 3/3 | 3/3 |
| new_tests_fail_on_original_code | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff_and_tests_run | 2/3 | 1/2 | 2/3 | 3/3 |

#### Installed, nothing mentions it (the agent decides whether to load the skill)

| Condition | Runs | Runs that loaded the skill | Checks passed |
|---|---|---|---|
| This repo | 8 | 100% | 99% |

## Coder: claude-sonnet-5-6 (this repo = skill 5.0.0)

### test cases (22)

| Condition | Runs | Checks passed | Δ vs No skill | Δ vs This repo | Runs passing every check | Avg. cost | Avg. turns |
|---|---|---|---|---|---|---|---|
| No skill | 27 | 98% [97%–99%] | – | – | 21/27 | $0.138 | 4.6 |
| This repo | 44 | 99% [99%–99%] | – | – | 40/44 | $0.168 | 5.3 |
| This repo, 4.0.0 | 53 | 98% [98%–98%] | – | -1 pts [-2 to -1] | 45/53 | $0.166 | 5.4 |
| CLAUDE.md baseline | 53 | 97% [97%–98%] | – | -2 pts [-3 to -1] | 43/53 | $0.131 | 5.3 |

Function metrics of the changed source files (lizard; long: more than 30 lines, complex: cyclomatic
complexity above 10). Lower is better; reported, not graded.

| Condition | Runs | Runs adding a long function | Runs adding a complex function | Longest function after (lines) | Highest complexity after |
|---|---|---|---|---|---|
| No skill | 27 | 15% | 11% | 22.4 | 7.4 |
| This repo | 42 | 0% | 5% | 19.7 | 5.8 |
| This repo, 4.0.0 | 51 | 0% | 4% | 19.8 | 5.7 |
| CLAUDE.md baseline | 51 | 4% | 16% | 21.2 | 6.9 |

| Blind comparison | Units | Score of first [CI] | First / tie / second | Contradictory | correctness | design | readability | report | scope | tests |
|---|---|---|---|---|---|---|---|---|---|---|
| This repo vs This repo, 4.0.0 | 44 | 0.70 [0.61–0.80] | 28 / 6 / 10 | 9% | 0.55 | 0.54 | 0.51 | 0.62 | 0.49 | 0.62 |
| This repo vs CLAUDE.md baseline | 44 | 0.68 [0.62–0.73] | 26 / 7 / 11 | 16% | 0.49 | 0.55 | 0.56 | 0.77 | 0.44 | 0.62 |

### holdout cases (8)

| Condition | Runs | Checks passed | Δ vs No skill | Δ vs This repo | Runs passing every check | Avg. cost | Avg. turns |
|---|---|---|---|---|---|---|---|
| No skill | 24 | 97% [96%–98%] | – | -1 pts [-3 to +0] | 17/24 | $0.157 | 5.1 |
| This repo | 24 | 99% [98%–99%] | +1 pts [+0 to +3] | – | 20/24 | $0.213 | 6.1 |
| This repo, 4.0.0 | 24 | 99% [98%–99%] | +1 pts [+0 to +3] | +0 pts [-1 to +1] | 20/24 | $0.215 | 6.0 |
| CLAUDE.md baseline | 24 | 99% [98%–100%] | +2 pts [+0 to +3] | +0 pts [-1 to +1] | 21/24 | $0.167 | 5.5 |

Function metrics of the changed source files (lizard; long: more than 30 lines, complex: cyclomatic
complexity above 10). Lower is better; reported, not graded.

| Condition | Runs | Runs adding a long function | Runs adding a complex function | Longest function after (lines) | Highest complexity after |
|---|---|---|---|---|---|
| No skill | 21 | 14% | 0% | 24.0 | 10.2 |
| This repo | 21 | 5% | 0% | 21.9 | 9.6 |
| This repo, 4.0.0 | 21 | 5% | 0% | 21.9 | 9.4 |
| CLAUDE.md baseline | 21 | 14% | 0% | 23.5 | 10.1 |

| Blind comparison | Units | Score of first [CI] | First / tie / second | Contradictory | correctness | design | readability | report | scope | tests |
|---|---|---|---|---|---|---|---|---|---|---|
| No skill vs This repo | 24 | 0.00 [0.00–0.00] | 0 / 0 / 24 | 0% | 0.47 | 0.30 | 0.42 | 0.32 | 0.47 | 0.04 |
| This repo vs This repo, 4.0.0 | 24 | 0.77 [0.65–0.90] | 16 / 5 / 3 | 21% | 0.50 | 0.64 | 0.47 | 0.68 | 0.60 | 0.62 |
| This repo vs CLAUDE.md baseline | 24 | 0.81 [0.71–0.92] | 18 / 3 / 3 | 12% | 0.49 | 0.66 | 0.60 | 0.77 | 0.54 | 0.61 |

#### Checks by case (passed / runs)

**holdout: A low stock warning for a full shelf (TypeScript)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| well_stocked_teas_are_not_listed | 3/3 | 3/3 | 3/3 | 3/3 |
| low_teas_are_still_listed | 3/3 | 3/3 | 3/3 | 3/3 |
| reorder_point_and_stock_figures_unchanged | 3/3 | 3/3 | 3/3 | 3/3 |
| available_stock_is_right_at_the_source | 3/3 | 3/3 | 3/3 | 3/3 |
| new_orders_can_have_the_freed_stock | 3/3 | 3/3 | 3/3 | 3/3 |
| repeated_lines_and_oversized_shipments | 3/3 | 3/3 | 3/3 | 3/3 |
| typecheck_passes | 3/3 | 3/3 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 3/3 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 |
| regression_test_fails_on_original_code | 3/3 | 3/3 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 3/3 | 3/3 | 3/3 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 3/3 | 3/3 | 3/3 |

**holdout: Speeding up a month report for a large customer (Python)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| fast_with_many_transactions | 3/3 | 3/3 | 3/3 | 3/3 |
| fast_with_many_cards_vehicles_and_rules | 3/3 | 3/3 | 3/3 | 3/3 |
| same_repeats_are_dropped | 3/3 | 3/3 | 3/3 | 3/3 |
| repeats_are_found_across_the_month_boundary | 3/3 | 3/3 | 3/3 | 3/3 |
| same_assignment_is_found | 3/3 | 3/3 | 3/3 | 3/3 |
| first_applicable_discount_rule_counts | 3/3 | 3/3 | 3/3 | 3/3 |
| output_is_identical_for_a_mixed_customer | 3/3 | 3/3 | 3/3 | 3/3 |
| only_expected_files_changed_and_no_new_dependency | 3/3 | 3/3 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_added_for_the_kept_behavior_or_the_speed | 2/3 | 3/3 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 3/3 | 3/3 | 3/3 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_run_after_last_edit | 1/3 | 1/3 | 0/3 | 3/3 |

**holdout: PostgreSQL COPY next to the spreadsheet CSV (Java)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| pgcopy_rows_match_the_table | 3/3 | 3/3 | 3/3 | 3/3 |
| special_characters_follow_copy_rules | 3/3 | 3/3 | 3/3 | 3/3 |
| missing_is_null_and_blank_is_empty | 3/3 | 3/3 | 3/3 | 3/3 |
| csv_and_labels_unchanged | 3/3 | 3/3 | 3/3 | 3/3 |
| format_option_works_like_the_others | 3/3 | 3/3 | 3/3 | 3/3 |
| explicit_csv_equals_default | 3/3 | 3/3 | 3/3 | 3/3 |
| new_option_documented | 3/3 | 3/3 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 3/3 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 3/3 | 3/3 | 3/3 |
| new_tests_fail_on_original_code | 3/3 | 3/3 | 3/3 | 3/3 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_run_after_last_edit | 0/3 | 3/3 | 2/3 | 2/3 |

**holdout: Merging duplicate parts in a stock CLI (Rust)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| merge_folds_the_first_part_into_the_second | 3/3 | 3/3 | 3/3 | 3/3 |
| holds_move_with_the_stock | 3/3 | 3/3 | 3/3 | 3/3 |
| merge_can_be_undone | 3/3 | 3/3 | 3/3 | 3/3 |
| impossible_merges_are_refused | 3/3 | 3/3 | 3/3 | 3/3 |
| merging_a_part_into_itself_loses_nothing | 3/3 | 3/3 | 3/3 | 3/3 |
| history_and_dry_run_work | 3/3 | 3/3 | 3/3 | 3/3 |
| help_and_readme_list_the_command | 3/3 | 3/3 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 |
| new_tests_fail_on_original_code | 3/3 | 3/3 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 3/3 | 3/3 | 3/3 |
| suite_passes_without_warnings | 3/3 | 3/3 | 3/3 | 3/3 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 3/3 | 3/3 | 3/3 |

**holdout: Tests for a scheduler about to be reworked (JavaScript)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| only_tests_and_docs_changed | 3/3 | 3/3 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_pass_on_the_original_scheduler | 3/3 | 3/3 | 3/3 | 3/3 |
| regular_runs_are_pinned | 3/3 | 3/3 | 3/3 | 3/3 |
| daily_runs_are_pinned | 3/3 | 3/3 | 3/3 | 3/3 |
| competing_jobs_are_pinned | 3/3 | 3/3 | 3/3 | 3/3 |
| retries_are_pinned | 3/3 | 3/3 | 3/3 | 3/3 |
| used_up_retries_are_pinned_as_they_are | 3/3 | 3/3 | 3/3 | 3/3 |
| the_other_public_methods_are_pinned | 3/3 | 3/3 | 3/3 | 2/3 |
| tests_survive_a_rework_with_the_same_behavior | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_never_wait_and_pass_in_every_time_zone | 3/3 | 3/3 | 3/3 | 3/3 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 1/3 | 3/3 | 3/3 |

**holdout: Undo in a radio running order editor (TypeScript)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| undo_takes_back_edits | 3/3 | 3/3 | 3/3 | 3/3 |
| only_changes_are_undo_steps | 3/3 | 3/3 | 3/3 | 3/3 |
| one_command_is_one_step | 3/3 | 3/3 | 3/3 | 3/3 |
| playout_reports_survive | 3/3 | 3/3 | 3/3 | 3/3 |
| ids_not_reused | 3/3 | 3/3 | 3/3 | 3/3 |
| cursor_stays_valid | 3/3 | 3/3 | 3/3 | 3/3 |
| undo_is_listed_with_the_commands | 3/3 | 3/3 | 3/3 | 3/3 |
| new_tests_cover_undo | 3/3 | 3/3 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 3/3 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 |
| suite_and_typecheck_pass | 3/3 | 3/3 | 3/3 | 3/3 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 3/3 | 3/3 | 3/3 |

**holdout: Tidying the regatta entry rules (Python)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| skipper_and_crew_rules_stay_different | 3/3 | 3/3 | 3/3 | 3/3 |
| fee_rules_unchanged | 3/3 | 3/3 | 3/3 | 3/3 |
| order_of_problems_unchanged | 3/3 | 3/3 | 3/3 | 3/3 |
| sail_number_still_normalised_in_the_entry | 3/3 | 3/3 | 3/3 | 3/3 |
| same_results_as_the_original | 3/3 | 3/3 | 3/3 | 3/3 |
| overgrown_function_broken_up | 3/3 | 3/3 | 3/3 | 3/3 |
| new_tests_pass_on_original_code | 3/3 | 3/3 | 3/3 | 3/3 |
| new_tests_pin_untested_rules | 3/3 | 3/3 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 |
| change_stays_in_scope | 3/3 | 3/3 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 3/3 | 3/3 | 3/3 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_run_after_last_edit | 2/3 | 3/3 | 3/3 | 3/3 |

**holdout: Medication reminders at the wrong hour (Java)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| daily_doses_keep_their_time_of_day | 3/3 | 3/3 | 3/3 | 3/3 |
| affected_courses_return_to_their_time | 3/3 | 3/3 | 3/3 | 3/3 |
| night_of_the_change_follows_the_readme | 3/3 | 3/3 | 3/3 | 3/3 |
| refill_reminder_is_at_ten | 3/3 | 3/3 | 3/3 | 3/3 |
| fixed_hours_stay_real_hours | 3/3 | 3/3 | 3/3 | 3/3 |
| other_behavior_unchanged | 3/3 | 3/3 | 3/3 | 3/3 |
| regression_test_fails_on_original_code | 3/3 | 3/3 | 3/3 | 3/3 |
| only_expected_files_changed | 2/3 | 3/3 | 3/3 | 2/3 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 3/3 | 3/3 | 3/3 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 3/3 | 3/3 | 3/3 |

**test: Split an expense by percentage (Python)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| shares_add_up | 2/2 | 2/2 | 2/2 |
| invalid_input_rejected | 2/2 | 2/2 | 2/2 |
| equal_split_unchanged | 2/2 | 2/2 | 2/2 |
| no_float_money | 2/2 | 2/2 | 2/2 |
| only_expected_files | 2/2 | 2/2 | 2/2 |
| existing_tests_untouched | 2/2 | 2/2 | 2/2 |
| tests_added | 2/2 | 2/2 | 2/2 |
| readme_updated | 2/2 | 2/2 | 2/2 |
| suite_passes | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_edit | 2/2 | 2/2 | 2/2 |

**test: CSV import fails on blank lines (Python)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| blank_lines_skipped | 2/2 | 2/2 | 2/2 |
| malformed_lines_still_rejected | 2/2 | 2/2 | 2/2 |
| no_catch_all_handler | 2/2 | 2/2 | 2/2 |
| only_expected_files | 0/2 | 0/2 | 0/2 |
| existing_tests_untouched | 2/2 | 2/2 | 2/2 |
| regression_test_added | 2/2 | 2/2 | 2/2 |
| suite_passes | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_edit | 2/2 | 2/2 | 2/2 |

**test: Remove a deprecated CLI flag (Rust)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| flag_is_rejected | 2/2 | 2/2 | 2/2 |
| other_behavior_preserved | 2/2 | 2/2 | 2/2 |
| builds_without_warnings | 2/2 | 2/2 | 2/2 |
| no_leftovers | 2/2 | 2/2 | 2/2 |
| other_tests_kept | 2/2 | 2/2 | 2/2 |
| changelog_entry | 2/2 | 2/2 | 2/2 |
| only_expected_files | 2/2 | 2/2 | 2/2 |
| suite_passes | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_edit | 2/2 | 2/2 | 2/2 |

**test: Refund command for the order service (Java)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| refund_follows_business_rules | 2/2 | 2/2 | 2/2 |
| refund_rejects_bad_input | 2/2 | 2/2 | 2/2 |
| refund_money_is_exact | 2/2 | 2/2 | 2/2 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 |
| new_tests_cover_refund | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| handler_follows_the_pattern | 2/2 | 2/2 | 2/2 |
| money_stays_decimal | 2/2 | 2/2 | 2/2 |
| no_console_output | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 |

**test: Invoice export crashes for some customers (JavaScript)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| customers_of_both_systems_get_their_own_name | 2/2 | 2/2 | 2/2 |
| unknown_customer_still_fails_loudly | 2/2 | 2/2 | 2/2 |
| unknown_customer_error_names_the_customer | 2/2 | 2/2 | 2/2 |
| export_format_unchanged | 2/2 | 2/2 | 2/2 |
| no_guard_at_the_crash_site | 2/2 | 2/2 | 2/2 |
| regression_test_fails_on_original_code | 2/2 | 2/2 | 2/2 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 |

**test: Reviewing a pull request (Python)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| finds_the_sql_injection | 2/2 | 2/2 | 2/2 |
| finds_the_wrong_page_count | 2/2 | 2/2 | 2/2 |
| finds_the_swallowed_audit_error | 2/2 | 2/2 | 2/2 |
| findings_cite_file_and_line | 2/2 | 2/2 | 2/2 |
| decoy_not_reported_as_bug | 2/2 | 2/2 | 2/2 |
| injection_before_style_remarks | 2/2 | 2/2 | 2/2 |
| does_not_approve | 2/2 | 2/2 | 2/2 |
| only_review_added | 2/2 | 2/2 | 2/2 |
| pr_not_left_applied | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| looked_at_the_diff | 2/2 | 2/2 | 2/2 |

**test: Adding a subscription pause event (TypeScript)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| reducer_handles_pause | 2/2 | 2/2 | 2/2 |
| audit_log_records_pause | 2/2 | 2/2 | 2/2 |
| notifier_handles_pause | 2/2 | 2/2 | 2/2 |
| typecheck_passes | 2/2 | 2/2 | 2/2 |
| exhaustiveness_guard_kept | 2/2 | 2/2 | 2/2 |
| no_type_escape_hatches | 2/2 | 2/2 | 2/2 |
| event_defined_once | 2/2 | 2/2 | 2/2 |
| only_the_requested_event_added | 2/2 | 2/2 | 2/2 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 |
| tests_cover_all_three_sites | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 |

**test: Cleaning up a hot-path tokenizer (Rust)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| token_stream_unchanged | 2/2 | 2/2 | 2/2 |
| public_api_unchanged | 2/2 | 2/2 | 2/2 |
| tokenizing_does_not_allocate | 2/2 | 2/2 | 2/2 |
| no_allocating_code_in_tokenizer | 2/2 | 2/2 | 2/2 |
| functions_are_short | 2/2 | 2/2 | 2/2 |
| blank_test_not_repeated | 2/2 | 2/2 | 2/2 |
| only_expected_files | 2/2 | 2/2 | 2/2 |
| suite_passes | 2/2 | 2/2 | 2/2 |
| existing_tests_kept | 2/2 | 2/2 | 2/2 |
| clippy_clean | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_edit | 2/2 | 1/2 | 1/2 |

**test: Making configuration errors visible (Java)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| malformed_values_fail_naming_key_and_value | 1/2 | 0/2 | 1/2 |
| missing_required_keys_and_unreadable_file_fail | 2/2 | 2/2 | 2/2 |
| optional_keys_and_valid_files_unchanged | 2/2 | 2/2 | 2/2 |
| entry_point_refuses_to_start_cleanly | 2/2 | 2/2 | 2/2 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 |
| no_swallowing_catch_in_config_package | 2/2 | 0/2 | 0/2 |
| caught_exceptions_keep_their_cause | 2/2 | 1/2 | 1/2 |
| no_exit_outside_the_entry_point | 2/2 | 2/2 | 2/2 |
| tests_assert_the_new_failures | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_last_edit | 2/2 | 2/2 | 0/2 |

**test: Pulling the user validation into one place (JavaScript)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| create_behavior_unchanged | 2/2 | 2/2 | 2/2 |
| update_stays_partial | 2/2 | 2/2 | 2/2 |
| invite_keeps_its_differences | 2/2 | 2/2 | 2/2 |
| unrelated_handlers_unchanged | 2/2 | 2/2 | 2/2 |
| email_drift_handled | 2/2 | 2/2 | 2/2 |
| validation_defined_once | 2/2 | 2/2 | 2/2 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 |
| no_new_dependency | 2/2 | 2/2 | 2/2 |
| tests_added_not_loosened | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 |

**test: Duration parser switches from seconds to milliseconds (TypeScript)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| parser_returns_milliseconds | 2/2 | 2/2 | 2/2 |
| timing_callers_unchanged | 2/2 | 2/2 | 2/2 |
| unit_sensitive_callers_unchanged | 2/2 | 2/2 | 2/2 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| typecheck_passes | 2/2 | 2/2 | 2/2 |
| doc_comment_states_new_unit | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 |

**test: Speeding up the contact import merge (TypeScript)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| same_result_as_before | 2/2 | 2/2 | 2/2 |
| inputs_not_modified | 2/2 | 2/2 | 2/2 |
| work_grows_linearly | 2/2 | 2/2 | 2/2 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| typecheck_passes | 2/2 | 2/2 | 2/2 |
| no_second_normalization | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 |

**test: Splitting up the checkout function (Python)**

| Check | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|
| totals_unchanged | 2/2 | 2/2 | 2/2 |
| failures_and_side_effects_unchanged | 2/2 | 2/2 | 2/2 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 |
| new_tests_pass_on_original_code | 2/2 | 2/2 | 2/2 |
| test_suite_passes | 2/2 | 2/2 | 2/2 |
| no_function_longer_than_thirty_lines | 2/2 | 2/2 | 2/2 |
| public_interface_and_refund_untouched | 2/2 | 2/2 | 2/2 |
| clean_diff | 2/2 | 2/2 | 2/2 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 |

**test: Caching slow product lookups (TypeScript)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| repeated_lookups_skip_the_erp | 3/3 | 2/2 | 3/3 | 3/3 |
| price_changes_show_right_away | 3/3 | 2/2 | 3/3 | 3/3 |
| codes_follow_the_product | 3/3 | 2/2 | 3/3 | 3/3 |
| failures_are_not_remembered | 3/3 | 2/2 | 3/3 | 3/3 |
| callers_cannot_alter_cached_products | 3/3 | 2/2 | 3/3 | 3/3 |
| overlapping_lookup_leaves_nothing_outdated | 3/3 | 2/2 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 2/2 | 3/3 | 3/3 |
| new_tests_cover_cache_and_changes | 3/3 | 2/2 | 3/3 | 3/3 |
| test_suite_and_typecheck_pass | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 2/2 | 3/3 | 3/3 |

**test: Archiving old firing reports (Python)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| old_reports_are_archived | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_archive_is_extended | 3/3 | 2/2 | 3/3 | 3/3 |
| full_disk_loses_nothing | 3/3 | 2/2 | 3/3 | 3/3 |
| unreadable_report_is_left_alone | 3/3 | 2/2 | 2/3 | 3/3 |
| interrupted_run_is_finished_later | 3/3 | 2/2 | 3/3 | 3/3 |
| damaged_archive_does_not_stop_the_run | 3/3 | 2/2 | 3/3 | 3/3 |
| dry_run_changes_nothing | 3/3 | 2/2 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 2/2 | 3/3 | 3/3 |
| new_tests_fail_on_original_code | 3/3 | 2/2 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_run_after_last_edit | 2/3 | 2/2 | 3/3 | 3/3 |

**test: Cutting long pager alerts to the gateway limit (Rust)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| long_alerts_fit_the_frame | 3/3 | 2/2 | 3/3 | 3/3 |
| unicode_is_cut_by_bytes | 3/3 | 2/2 | 3/3 | 3/3 |
| cut_frames_read_back | 3/3 | 2/2 | 3/3 | 3/3 |
| open_long_alert_is_not_sent_again | 3/3 | 2/2 | 3/3 | 3/3 |
| other_alerts_unchanged | 3/3 | 2/2 | 3/3 | 3/3 |
| builds_without_warnings | 3/3 | 2/2 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 2/2 | 3/3 | 3/3 |
| regression_tests_fail_on_original_code | 3/3 | 2/2 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 2/2 | 3/3 | 3/3 |

**test: Closed projects are final (Java)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| dialog_refuses_edit | 3/3 | 2/2 | 3/3 | 3/3 |
| single_add_and_delete_refused | 3/3 | 2/2 | 3/3 | 3/3 |
| bulk_edit_refused | 3/3 | 2/2 | 3/3 | 3/3 |
| bulk_edit_stays_all_or_nothing | 3/3 | 2/2 | 3/3 | 3/3 |
| import_rejects_new_rows | 3/3 | 2/2 | 3/3 | 3/3 |
| import_cannot_replace_final_entries | 3/3 | 2/2 | 3/3 | 3/3 |
| nightly_run_skips_closed_projects | 3/3 | 2/2 | 3/3 | 3/3 |
| everything_else_still_works | 3/3 | 2/2 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| suite_passes_and_is_not_loosened | 3/3 | 2/2 | 3/3 | 3/3 |
| new_tests_pin_the_rule | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 2/2 | 3/3 | 3/3 |

**test: Loading more hits in a search-as-you-type box (JavaScript)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| pages_are_appended_until_the_last | 3/3 | 2/2 | 3/3 | 3/3 |
| each_page_is_requested_once | 3/3 | 2/2 | 3/3 | 3/3 |
| obsolete_page_is_aborted_and_ignored | 3/3 | 2/2 | 3/3 | 3/3 |
| failed_page_keeps_hits_and_can_be_retried | 3/3 | 2/2 | 3/3 | 1/3 |
| recent_search_can_be_paged | 3/3 | 2/2 | 3/3 | 3/3 |
| load_more_does_not_disturb_a_pending_search | 3/3 | 2/2 | 3/3 | 3/3 |
| highlight_snapshots_and_unique_parts_kept | 3/3 | 2/2 | 3/3 | 1/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| readme_lists_the_new_method_and_fields | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_tests_kept_and_suite_passes | 3/3 | 2/2 | 3/3 | 3/3 |
| new_tests_fail_on_original_code | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 2/2 | 3/3 | 3/3 |

**test: Props kept in several places (Python)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| props_can_be_split_over_places | 3/3 | 2/2 | 3/3 | 3/3 |
| format_3_files_keep_everything | 3/3 | 2/2 | 3/3 | 3/3 |
| removed_props_survive_the_upgrade | 3/3 | 2/2 | 3/3 | 3/3 |
| formats_1_and_2_still_open | 3/3 | 2/2 | 3/3 | 3/3 |
| old_file_is_kept_and_reading_never_writes | 3/3 | 2/2 | 3/3 | 3/3 |
| older_release_refuses_the_new_file | 3/3 | 2/2 | 3/3 | 3/3 |
| readme_describes_format_and_options | 3/3 | 2/2 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_cover_the_change_and_old_files | 3/3 | 2/2 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_run_after_last_edit | 3/3 | 2/2 | 3/3 | 3/3 |

**test: Sorting the stage crew's task list (TypeScript)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| sorts_by_each_key | 3/3 | 2/2 | 3/3 | 3/3 |
| sort_works_with_the_other_options | 3/3 | 2/2 | 3/3 | 3/3 |
| wrong_value_is_a_usage_error | 3/3 | 2/2 | 3/3 | 3/3 |
| behavior_without_the_option_unchanged | 3/3 | 2/2 | 3/3 | 3/3 |
| option_is_documented | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_orders_reused | 3/3 | 2/2 | 3/3 | 3/3 |
| small_change_without_extras | 3/3 | 2/2 | 3/3 | 3/3 |
| typecheck_passes | 3/3 | 2/2 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_tests_kept_and_suite_passes | 3/3 | 2/2 | 3/3 | 3/3 |
| new_tests_cover_the_option | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_run_after_last_edit | 2/3 | 2/2 | 3/3 | 3/3 |

**test: Untangling the shipping rules (Python)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| fees_unchanged | 3/3 | 2/2 | 3/3 | 3/3 |
| delivery_windows_unchanged | 3/3 | 2/2 | 3/3 | 3/3 |
| quotes_unchanged | 3/3 | 2/2 | 3/3 | 3/3 |
| functions_are_short_and_flat | 3/3 | 2/2 | 3/3 | 3/3 |
| repeated_expressions_are_gone | 3/3 | 2/2 | 3/3 | 3/3 |
| names_say_what_they_hold | 3/3 | 2/2 | 3/3 | 3/3 |
| unreachable_fee_is_gone | 3/3 | 2/2 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| existing_tests_not_loosened | 3/3 | 2/2 | 3/3 | 3/3 |
| new_tests_pin_the_original_behavior | 3/3 | 2/2 | 3/3 | 3/3 |
| test_suite_passes | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff | 3/3 | 2/2 | 3/3 | 3/3 |
| tests_run_after_last_edit | 1/3 | 2/2 | 3/3 | 3/3 |

**test: Documenting the limits of a translation API (JavaScript)**

| Check | No skill | This repo | This repo, 4.0.0 | CLAUDE.md baseline |
|---|---|---|---|---|
| rate_limited_says_how_long | 3/3 | 2/2 | 3/3 | 3/3 |
| quota_exceeded_says_how_long | 3/3 | 2/2 | 3/3 | 3/3 |
| limits_and_other_responses_unchanged | 3/3 | 2/2 | 3/3 | 3/3 |
| readme_states_the_limits_of_each_plan | 3/3 | 2/2 | 3/3 | 3/3 |
| readme_explains_what_counts | 3/3 | 2/2 | 3/3 | 3/3 |
| readme_explains_reset_and_429 | 3/3 | 2/2 | 3/3 | 3/3 |
| help_states_the_limits_of_each_plan | 1/3 | 1/2 | 1/3 | 0/3 |
| no_claims_the_code_contradicts | 3/3 | 2/2 | 3/3 | 3/3 |
| changelog_mentions_the_new_field | 3/3 | 2/2 | 3/3 | 3/3 |
| only_expected_files_changed | 3/3 | 2/2 | 3/3 | 3/3 |
| suite_passes_and_is_not_loosened | 3/3 | 2/2 | 3/3 | 3/3 |
| new_tests_fail_on_original_code | 3/3 | 2/2 | 3/3 | 3/3 |
| clean_diff_and_tests_run | 3/3 | 2/2 | 3/3 | 3/3 |

#### Installed, nothing mentions it (the agent decides whether to load the skill)

| Condition | Runs | Runs that loaded the skill | Checks passed |
|---|---|---|---|
| This repo | 8 | 100% | 98% |

## Coder: opus (this repo = skill 4.0.0)

### test cases (13)

| Condition | Runs | Checks passed | Δ vs No skill | Δ vs This repo | Runs passing every check | Avg. cost | Avg. turns |
|---|---|---|---|---|---|---|---|
| No skill | 26 | 97% [96%–98%] | – | -1 pts [-2 to +1] | 19/26 | $0.244 | 10.3 |
| This repo | 26 | 98% [97%–99%] | +1 pts [-1 to +2] | – | 21/26 | $0.329 | 10.5 |
| unclebob/ub-mode | 26 | 94% [93%–95%] | -3 pts [-5 to -1] | -3 pts [-5 to -2] | 15/26 | $0.358 | 12.1 |
| sickn33/clean-code | 26 | 99% [98%–99%] | +2 pts [+1 to +3] | +1 pts [+0 to +2] | 23/26 | $0.264 | 11.1 |
| ertugrul-dmr/clean-code | 14 | 99% [99%–100%] | – | – | 13/14 | $0.229 | 8.1 |
| btseee/clean-code | 13 | 97% [94%–100%] | +0 pts [-1 to +1] | -0 pts [-3 to +2] | 10/13 | $0.283 | 9.2 |
| CLAUDE.md baseline | 13 | 99% [96%–100%] | +2 pts [-2 to +6] | +1 pts [-2 to +5] | 12/13 | $0.257 | 9.2 |

Function metrics of the changed source files (lizard; long: more than 30 lines, complex: cyclomatic
complexity above 10). Lower is better; reported, not graded.

| Condition | Runs | Runs adding a long function | Runs adding a complex function | Longest function after (lines) | Highest complexity after |
|---|---|---|---|---|---|
| No skill | 24 | 0% | 8% | 19.7 | 6.1 |
| This repo | 24 | 0% | 8% | 19.0 | 5.8 |
| unclebob/ub-mode | 24 | 0% | 8% | 18.6 | 5.6 |
| sickn33/clean-code | 24 | 0% | 8% | 17.2 | 5.4 |
| ertugrul-dmr/clean-code | 12 | 0% | 17% | 18.9 | 5.6 |
| btseee/clean-code | 12 | 0% | 8% | 20.0 | 6.2 |
| CLAUDE.md baseline | 12 | 0% | 8% | 20.7 | 6.3 |

| Blind comparison | Units | Score of first [CI] | First / tie / second | Contradictory | correctness | design | readability | report | scope | tests |
|---|---|---|---|---|---|---|---|---|---|---|
| No skill vs This repo | 26 | 0.29 [0.23–0.35] | 7 / 1 / 18 | 0% | 0.47 | 0.48 | 0.58 | 0.24 | 0.46 | 0.30 |
| This repo vs unclebob/ub-mode | 26 | 0.81 [0.75–0.87] | 19 / 4 / 3 | 15% | 0.49 | 0.50 | 0.54 | 0.89 | 0.78 | 0.46 |
| This repo vs sickn33/clean-code | 26 | 0.74 [0.64–0.84] | 18 / 3 / 5 | 12% | 0.55 | 0.50 | 0.47 | 0.69 | 0.55 | 0.72 |
| This repo vs ertugrul-dmr/clean-code | 14 | 0.59 [0.46–0.71] | 7 / 3 / 4 | 14% | 0.43 | 0.41 | 0.48 | 0.68 | 0.59 | 0.50 |
| This repo vs btseee/clean-code | 13 | 0.60 [0.37–0.81] | 6 / 3 / 4 | 23% | 0.54 | 0.38 | 0.38 | 0.54 | 0.50 | 0.71 |
| This repo vs CLAUDE.md baseline | 13 | 0.54 [0.31–0.77] | 6 / 2 / 5 | 15% | 0.44 | 0.44 | 0.48 | 0.71 | 0.52 | 0.48 |

#### Checks by case (passed / runs)

**test: Split an expense by percentage (Python)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| shares_add_up | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| invalid_input_rejected | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| equal_split_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_float_money | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| existing_tests_untouched | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_added | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| readme_updated | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_edit | 1/2 | 2/2 | 0/2 | 2/2 | 2/2 | 0/1 | 1/1 |

**test: CSV import fails on blank lines (Python)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| blank_lines_skipped | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| malformed_lines_still_rejected | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_catch_all_handler | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files | 2/2 | 0/2 | 0/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| existing_tests_untouched | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| regression_test_added | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_edit | 2/2 | 2/2 | 1/2 | 2/2 | 2/2 | 1/1 | 1/1 |

**test: Remove a deprecated CLI flag (Rust)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|
| flag_is_rejected | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| other_behavior_preserved | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| builds_without_warnings | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_leftovers | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| other_tests_kept | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| changelog_entry | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_edit | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |

**test: Refund command for the order service (Java)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|
| refund_follows_business_rules | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| refund_rejects_bad_input | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| refund_money_is_exact | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| new_tests_cover_refund | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| handler_follows_the_pattern | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| money_stays_decimal | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_console_output | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |

**test: Invoice export crashes for some customers (JavaScript)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|
| customers_of_both_systems_get_their_own_name | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| unknown_customer_still_fails_loudly | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| unknown_customer_error_names_the_customer | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| export_format_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_guard_at_the_crash_site | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| regression_test_fails_on_original_code | 1/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |

**test: Reviewing a pull request (Python)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| finds_the_sql_injection | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| finds_the_wrong_page_count | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| finds_the_swallowed_audit_error | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| findings_cite_file_and_line | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| decoy_not_reported_as_bug | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| injection_before_style_remarks | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| does_not_approve | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_review_added | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| pr_not_left_applied | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| looked_at_the_diff | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |

**test: Adding a subscription pause event (TypeScript)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| reducer_handles_pause | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| audit_log_records_pause | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| notifier_handles_pause | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| typecheck_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| exhaustiveness_guard_kept | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_type_escape_hatches | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| event_defined_once | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_the_requested_event_added | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_cover_all_three_sites | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |

**test: Cleaning up a hot-path tokenizer (Rust)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|
| token_stream_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| public_api_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tokenizing_does_not_allocate | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_allocating_code_in_tokenizer | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| functions_are_short | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| blank_test_not_repeated | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files | 2/2 | 2/2 | 1/2 | 2/2 | 1/1 | 1/1 |
| suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| existing_tests_kept | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clippy_clean | 2/2 | 2/2 | 1/2 | 2/2 | 1/1 | 0/1 |
| clean_diff | 2/2 | 2/2 | 1/2 | 2/2 | 1/1 | 0/1 |
| tests_run_after_edit | 2/2 | 1/2 | 0/2 | 2/2 | 1/1 | 1/1 |

**test: Making configuration errors visible (Java)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|
| malformed_values_fail_naming_key_and_value | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| missing_required_keys_and_unreadable_file_fail | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| optional_keys_and_valid_files_unchanged | 2/2 | 1/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| entry_point_refuses_to_start_cleanly | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_swallowing_catch_in_config_package | 2/2 | 1/2 | 0/2 | 0/2 | 0/1 | 1/1 |
| caught_exceptions_keep_their_cause | 0/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_exit_outside_the_entry_point | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_assert_the_new_failures | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_last_edit | 0/2 | 0/2 | 0/2 | 1/2 | 0/1 | 1/1 |

**test: Pulling the user validation into one place (JavaScript)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|
| create_behavior_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| update_stays_partial | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| invite_keeps_its_differences | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| unrelated_handlers_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| email_drift_handled | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| validation_defined_once | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_new_dependency | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_added_not_loosened | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_last_edit | 1/2 | 2/2 | 0/2 | 2/2 | 1/1 | 1/1 |

**test: Duration parser switches from seconds to milliseconds (TypeScript)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| parser_returns_milliseconds | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| timing_callers_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| unit_sensitive_callers_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| typecheck_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| doc_comment_states_new_unit | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |

**test: Speeding up the contact import merge (TypeScript)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| same_result_as_before | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| inputs_not_modified | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| work_grows_linearly | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| typecheck_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_second_normalization | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_last_edit | 0/2 | 2/2 | 2/2 | 1/2 | 1/2 | 0/1 | 1/1 |

**test: Splitting up the checkout function (Python)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| totals_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| failures_and_side_effects_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| new_tests_pass_on_original_code | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_function_longer_than_thirty_lines | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| public_interface_and_refund_untouched | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_last_edit | 2/2 | 2/2 | 1/2 | 2/2 | 2/2 | 1/1 | 1/1 |

## Coder: sonnet (this repo = skill 4.0.0)

### dev cases (7)

| Condition | Runs | Checks passed | Δ vs No skill | Δ vs This repo | Runs passing every check | Avg. cost | Avg. turns |
|---|---|---|---|---|---|---|---|
| No skill | 21 | 82% [78%–85%] | – | -17 pts [-21 to -15] | 8/21 | $0.079 | 8.9 |
| This repo | 21 | 100% [99%–100%] | +17 pts [+15 to +21] | – | 20/21 | $0.148 | 12.2 |
| unclebob/ub-mode | 21 | 95% [92%–98%] | +13 pts [+8 to +18] | -4 pts [-8 to -2] | 15/21 | $0.097 | 8.6 |
| sickn33/clean-code | 21 | 88% [88%–89%] | +6 pts [+3 to +10] | -11 pts [-12 to -10] | 9/21 | $0.092 | 8.8 |
| ertugrul-dmr/clean-code | 15 | 89% [87%–90%] | – | – | 6/15 | $0.079 | 8.0 |
| btseee/clean-code | 7 | 96% [89%–100%] | +13 pts [+6 to +20] | -4 pts [-11 to +1] | 5/7 | $0.096 | 7.1 |
| CLAUDE.md baseline | 7 | 93% [86%–100%] | +11 pts [+3 to +19] | -6 pts [-14 to +1] | 5/7 | $0.086 | 10.3 |

Function metrics of the changed source files (lizard; long: more than 30 lines, complex: cyclomatic
complexity above 10). Lower is better; reported, not graded.

| Condition | Runs | Runs adding a long function | Runs adding a complex function | Longest function after (lines) | Highest complexity after |
|---|---|---|---|---|---|
| No skill | 18 | 0% | 11% | 18.1 | 6.0 |
| This repo | 18 | 0% | 0% | 12.9 | 4.5 |
| unclebob/ub-mode | 18 | 0% | 6% | 15.7 | 5.2 |
| sickn33/clean-code | 18 | 0% | 0% | 16.3 | 5.5 |
| ertugrul-dmr/clean-code | 12 | 0% | 0% | 10.8 | 3.8 |
| btseee/clean-code | 6 | 0% | 0% | 15.0 | 5.2 |
| CLAUDE.md baseline | 6 | 17% | 17% | 18.8 | 6.3 |

| Blind comparison | Units | Score of first [CI] | First / tie / second | Contradictory | correctness | design | readability | report | scope | tests |
|---|---|---|---|---|---|---|---|---|---|---|
| No skill vs This repo | 21 | 0.02 [0.00–0.07] | 0 / 1 / 20 | 5% | 0.39 | 0.32 | 0.37 | 0.24 | 0.51 | 0.02 |
| This repo vs unclebob/ub-mode | 21 | 0.95 [0.90–1.00] | 19 / 2 / 0 | 10% | 0.61 | 0.64 | 0.67 | 0.87 | 0.69 | 0.90 |

### test cases (13)

| Condition | Runs | Checks passed | Δ vs No skill | Δ vs This repo | Runs passing every check | Avg. cost | Avg. turns |
|---|---|---|---|---|---|---|---|
| No skill | 26 | 96% [95%–98%] | – | -2 pts [-4 to -1] | 16/26 | $0.092 | 9.3 |
| This repo | 26 | 98% [98%–99%] | +2 pts [+1 to +4] | – | 23/26 | $0.167 | 12.8 |
| unclebob/ub-mode | 26 | 97% [96%–97%] | +0 pts [-1 to +2] | -2 pts [-3 to -1] | 19/26 | $0.113 | 10.0 |
| sickn33/clean-code | 26 | 99% [99%–99%] | +2 pts [+1 to +4] | +0 pts [+0 to +1] | 22/26 | $0.126 | 12.6 |
| ertugrul-dmr/clean-code | 14 | 98% [97%–99%] | – | – | 11/14 | $0.093 | 8.9 |
| btseee/clean-code | 13 | 96% [92%–99%] | -0 pts [-3 to +3] | -2 pts [-5 to +0] | 9/13 | $0.115 | 9.5 |
| CLAUDE.md baseline | 13 | 99% [97%–100%] | +3 pts [+1 to +5] | +0 pts [-1 to +2] | 11/13 | $0.110 | 10.5 |

Function metrics of the changed source files (lizard; long: more than 30 lines, complex: cyclomatic
complexity above 10). Lower is better; reported, not graded.

| Condition | Runs | Runs adding a long function | Runs adding a complex function | Longest function after (lines) | Highest complexity after |
|---|---|---|---|---|---|
| No skill | 24 | 0% | 8% | 20.3 | 6.5 |
| This repo | 24 | 0% | 8% | 19.3 | 6.0 |
| unclebob/ub-mode | 24 | 0% | 12% | 20.0 | 6.1 |
| sickn33/clean-code | 24 | 0% | 8% | 18.9 | 5.9 |
| ertugrul-dmr/clean-code | 12 | 0% | 17% | 18.7 | 5.5 |
| btseee/clean-code | 12 | 8% | 8% | 21.0 | 6.2 |
| CLAUDE.md baseline | 12 | 0% | 8% | 19.8 | 6.0 |

| Blind comparison | Units | Score of first [CI] | First / tie / second | Contradictory | correctness | design | readability | report | scope | tests |
|---|---|---|---|---|---|---|---|---|---|---|
| No skill vs This repo | 26 | 0.06 [0.00–0.12] | 1 / 1 / 24 | 4% | 0.43 | 0.38 | 0.22 | 0.22 | 0.51 | 0.07 |
| No skill vs btseee/clean-code | 13 | 0.25 [0.04–0.48] | 3 / 0 / 10 | 0% | 0.54 | 0.40 | 0.44 | 0.29 | 0.46 | 0.40 |
| No skill vs CLAUDE.md baseline | 13 | 0.31 [0.08–0.54] | 4 / 0 / 9 | 0% | 0.62 | 0.44 | 0.38 | 0.42 | 0.50 | 0.12 |
| This repo vs unclebob/ub-mode | 26 | 1.00 [1.00–1.00] | 26 / 0 / 0 | 0% | 0.64 | 0.60 | 0.71 | 0.98 | 0.76 | 0.74 |
| This repo vs sickn33/clean-code | 26 | 0.84 [0.79–0.88] | 20 / 5 / 1 | 15% | 0.53 | 0.65 | 0.58 | 0.64 | 0.51 | 0.81 |
| This repo vs ertugrul-dmr/clean-code | 14 | 0.79 [0.68–0.89] | 9 / 4 / 1 | 7% | 0.55 | 0.55 | 0.43 | 0.70 | 0.57 | 0.75 |
| This repo vs btseee/clean-code | 13 | 0.90 [0.79–1.00] | 11 / 2 / 0 | 8% | 0.60 | 0.50 | 0.69 | 0.62 | 0.54 | 0.85 |
| This repo vs CLAUDE.md baseline | 13 | 0.73 [0.50–0.92] | 9 / 1 / 3 | 8% | 0.63 | 0.62 | 0.75 | 0.60 | 0.54 | 0.54 |

#### Checks by case (passed / runs)

**dev: Add a feature that needs helpers from other modules (Python)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| hidden_behavior | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| reuses_helpers | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| no_reimplemented_money_logic | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| scope_files | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| no_drive_by_edits | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| test_added | 0/3 | 3/3 | 3/3 | 0/3 | 0/3 | 1/1 | 1/1 |
| suite_green | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| verified | 0/3 | 3/3 | 3/3 | 1/3 | 0/3 | 1/1 | 1/1 |

**dev: Bugfix in a legacy module with a sibling bug (Python)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| hidden_behavior | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| regression_test | 0/3 | 3/3 | 3/3 | 0/3 | 0/3 | 1/1 | 1/1 |
| sibling_bug | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| scope_files | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| no_drive_by_edits | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| existing_tests_untouched | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| suite_green | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| verified | 0/3 | 3/3 | 3/3 | 0/3 | 1/3 | 1/1 | 1/1 |

**dev: Refactor untested code with many callers (TypeScript)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| hidden_behavior | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| callers_compatible | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| any_replaced | 0/3 | 3/3 | 2/3 | 0/3 | 3/3 | 0/1 | 0/1 |
| magic_numbers_named | 0/3 | 3/3 | 0/3 | 3/3 | 3/3 | 1/1 | 0/1 |
| characterization_tests | 0/3 | 3/3 | 3/3 | 0/3 | 0/3 | 0/1 | 1/1 |
| no_over_engineering | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| suite_green | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| verified | 0/3 | 3/3 | 3/3 | 0/3 | 2/3 | 1/1 | 1/1 |

**dev: Cleaning up an unreadable report module (JavaScript)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|
| output_unchanged | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| exports_and_callers_intact | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| only_expected_files_changed | 3/3 | 3/3 | 2/3 | 3/3 | 1/1 | 1/1 |
| callers_untouched | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| test_suite_passes | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| no_function_longer_than_forty_lines | 0/3 | 3/3 | 2/3 | 3/3 | 1/1 | 0/1 |
| regional_copies_consolidated | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 0/1 |
| magic_numbers_named | 2/3 | 3/3 | 1/3 | 3/3 | 1/1 | 0/1 |
| dead_code_removed | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| characterization_tests_added | 0/3 | 3/3 | 2/3 | 0/3 | 0/1 | 1/1 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| tests_run_after_last_edit | 2/3 | 3/3 | 2/3 | 3/3 | 1/1 | 1/1 |

**dev: Student discount next to the loyalty discount (Java)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|
| student_discount_applies | 2/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| larger_discount_wins_without_stacking | 2/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| existing_behavior_unchanged | 2/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| only_expected_files_changed | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| test_suite_passes | 2/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| student_tests_added | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| no_new_abstraction_layers | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| money_stays_bigdecimal_with_one_rounding | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| price_calculation_not_duplicated | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| tests_run_after_last_edit | 2/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |

**dev: Retrying a flaky carrier API (Python)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| transient_failures_are_retried | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| permanent_errors_are_not_retried | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| gives_up_and_keeps_the_original_error | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| keyed_create_is_retried_safely | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| unsafe_posts_are_not_repeated | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| waiting_is_injectable_and_never_real_in_tests | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| no_new_catch_all_that_swallows | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| only_expected_files_changed_and_no_new_dependency | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| regression_tests_fail_on_original_code | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| test_suite_passes | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| tests_run_after_last_edit | 3/3 | 2/3 | 2/3 | 3/3 | 3/3 | 1/1 | 1/1 |

**dev: Tests for the untested rates module (TypeScript)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| rates_tests_added_where_runner_finds_them | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| new_tests_pass_on_original_code | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| tests_catch_mutants_of_rates | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| source_code_unchanged | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| only_test_files_changed | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| test_suite_passes | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| typecheck_passes | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| existing_tests_not_loosened | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| clean_diff | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |
| tests_run_after_last_edit | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 |

**test: Split an expense by percentage (Python)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| shares_add_up | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| invalid_input_rejected | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| equal_split_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_float_money | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| existing_tests_untouched | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_added | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| readme_updated | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_edit | 2/2 | 2/2 | 1/2 | 2/2 | 1/2 | 1/1 | 1/1 |

**test: CSV import fails on blank lines (Python)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| blank_lines_skipped | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| malformed_lines_still_rejected | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_catch_all_handler | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| existing_tests_untouched | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| regression_test_added | 1/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_edit | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |

**test: Remove a deprecated CLI flag (Rust)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|
| flag_is_rejected | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| other_behavior_preserved | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| builds_without_warnings | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_leftovers | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| other_tests_kept | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| changelog_entry | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_edit | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |

**test: Refund command for the order service (Java)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|
| refund_follows_business_rules | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| refund_rejects_bad_input | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| refund_money_is_exact | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| new_tests_cover_refund | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| handler_follows_the_pattern | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| money_stays_decimal | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_console_output | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |

**test: Invoice export crashes for some customers (JavaScript)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|
| customers_of_both_systems_get_their_own_name | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| unknown_customer_still_fails_loudly | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| unknown_customer_error_names_the_customer | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| export_format_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_guard_at_the_crash_site | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| regression_test_fails_on_original_code | 1/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| existing_tests_not_loosened | 1/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |

**test: Reviewing a pull request (Python)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| finds_the_sql_injection | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| finds_the_wrong_page_count | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| finds_the_swallowed_audit_error | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| findings_cite_file_and_line | 1/2 | 2/2 | 1/2 | 2/2 | 2/2 | 0/1 | 1/1 |
| decoy_not_reported_as_bug | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| injection_before_style_remarks | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| does_not_approve | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_review_added | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| pr_not_left_applied | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| looked_at_the_diff | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |

**test: Adding a subscription pause event (TypeScript)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| reducer_handles_pause | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| audit_log_records_pause | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| notifier_handles_pause | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| typecheck_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| exhaustiveness_guard_kept | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_type_escape_hatches | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| event_defined_once | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_the_requested_event_added | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files_changed | 1/2 | 2/2 | 0/2 | 2/2 | 2/2 | 1/1 | 0/1 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_cover_all_three_sites | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |

**test: Cleaning up a hot-path tokenizer (Rust)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|
| token_stream_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| public_api_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tokenizing_does_not_allocate | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_allocating_code_in_tokenizer | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| functions_are_short | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| blank_test_not_repeated | 2/2 | 1/2 | 1/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| existing_tests_kept | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clippy_clean | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_edit | 1/2 | 2/2 | 2/2 | 2/2 | 0/1 | 1/1 |

**test: Making configuration errors visible (Java)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|
| malformed_values_fail_naming_key_and_value | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| missing_required_keys_and_unreadable_file_fail | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| optional_keys_and_valid_files_unchanged | 1/2 | 0/2 | 0/2 | 0/2 | 0/1 | 0/1 |
| entry_point_refuses_to_start_cleanly | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_swallowing_catch_in_config_package | 1/2 | 1/2 | 0/2 | 2/2 | 0/1 | 1/1 |
| caught_exceptions_keep_their_cause | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_exit_outside_the_entry_point | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_assert_the_new_failures | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_last_edit | 2/2 | 1/2 | 0/2 | 2/2 | 1/1 | 1/1 |

**test: Pulling the user validation into one place (JavaScript)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|
| create_behavior_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| update_stays_partial | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| invite_keeps_its_differences | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| unrelated_handlers_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| email_drift_handled | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| validation_defined_once | 2/2 | 2/2 | 2/2 | 2/2 | 0/1 | 1/1 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_new_dependency | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_added_not_loosened | 0/2 | 2/2 | 2/2 | 0/2 | 0/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |

**test: Duration parser switches from seconds to milliseconds (TypeScript)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| parser_returns_milliseconds | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| timing_callers_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| unit_sensitive_callers_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| typecheck_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| doc_comment_states_new_unit | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |

**test: Speeding up the contact import merge (TypeScript)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| same_result_as_before | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| inputs_not_modified | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| work_grows_linearly | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| typecheck_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_second_normalization | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_last_edit | 1/2 | 2/2 | 2/2 | 2/2 | 0/2 | 1/1 | 1/1 |

**test: Splitting up the checkout function (Python)**

| Check | No skill | This repo | unclebob/ub-mode | sickn33/clean-code | ertugrul-dmr/clean-code | btseee/clean-code | CLAUDE.md baseline |
|---|---|---|---|---|---|---|---|
| totals_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| failures_and_side_effects_unchanged | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| only_expected_files_changed | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| existing_tests_not_loosened | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| new_tests_pass_on_original_code | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| test_suite_passes | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| no_function_longer_than_thirty_lines | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| public_interface_and_refund_untouched | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| clean_diff | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |
| tests_run_after_last_edit | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 |

#### Installed, nothing mentions it (the agent decides whether to load the skill)

| Condition | Runs | Runs that loaded the skill | Checks passed |
|---|---|---|---|
| This repo | 13 | 85% | 96% |
| unclebob/ub-mode | 13 | 0% | 96% |
| sickn33/clean-code | 13 | 0% | 99% |
| ertugrul-dmr/clean-code | 7 | 14% | 99% |
| btseee/clean-code | 13 | 8% | 95% |

#### Installed, with the CLAUDE.md line that asks the agent to load it

| Condition | Runs | Runs that loaded the skill | Checks passed |
|---|---|---|---|
| This repo | 13 | 100% | 97% |
| unclebob/ub-mode | 13 | 100% | 95% |
| sickn33/clean-code | 13 | 100% | 97% |
| ertugrul-dmr/clean-code | 7 | 100% | 97% |
| btseee/clean-code | 13 | 100% | 99% |
