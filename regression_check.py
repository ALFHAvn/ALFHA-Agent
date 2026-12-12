"""Resource-gated, serialized trusted regression runner; never runs live evals."""
import argparse
import sys
import unittest
from resource_readiness import check_readiness, workload_guard

MODULES = ('test_agent tests.test_evaluation_controller tests.test_benchmark_reporting '
    'tests.test_functional_evaluation tests.test_execution_backend tests.test_docker_transport '
    'tests.test_functional_worker tests.test_task_summary_profile tests.test_allocator_profile tests.test_order_quote_profile tests.test_restock_profile tests.test_restock_pack_size_profile tests.test_coverage_summary_profile tests.test_coverage_utilization_profile tests.test_functional_benchmark tests.test_runtime_diagnosis '
    'tests.test_actionable_feedback tests.test_checkpoint_integrity tests.test_git_checkpoints '
    'tests.test_multi_file_tasks tests.test_coding_workflow tests.test_tool_protocol tests.test_dependency_preflight '
    'tests.test_proposal_protocol tests.test_proposal_analysis tests.test_structured_preparation '
    'tests.test_docker_readiness tests.test_candidate_validation_preparation tests.test_probe_stop '
    'tests.test_string_policy tests.test_normalize_scope tests.test_structured_reliability '
    'tests.test_structured_contracts tests.test_focused_retest tests.test_multiline_protocol '
    'tests.test_coding_plan tests.test_interactive_review tests.test_review_pilot tests.test_exact_context tests.test_review_generation '
    'tests.test_review_acceptance tests.test_review_audit tests.test_review_python tests.test_review_checklist tests.test_selected_regions test_region_review tests.test_region_request tests.test_region_coordinator tests.test_region_transport tests.test_region_handoff test_region_generation tests.test_task_manager_preparation tests.test_task_manager_review_example tests.test_storage_scope_prototype tests.test_task_manager_profile tests.test_task_manager_cli_profile tests.test_task_manager_pending_profile tests.test_pending_report_replay tests.test_task_manager_focused_pending_profile '
    'tests.test_coding_review tests.test_focused_runs_plan tests.test_runs_profile tests.test_search_correction_plan '
    'tests.test_task_manager_coder_storage_profile tests.test_task_manager_search_plan '
    'tests.test_task_manager_search_profile tests.test_task_manager_rename_profile tests.test_task_manager_complete_profile tests.test_stats_owned_preparation tests.test_regression_check').split()

PUBLIC_SMOKE_TESTS = (
    'tests.test_regression_check',
    'tests.test_tool_protocol.SDKContractTests',
    'tests.test_review_checklist',
    'tests.test_storage_scope_prototype',
    'tests.test_region_transport',
)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--public-smoke', action='store_true',
                        help='Run offline smoke checks using only files in the public snapshot.')
    args = parser.parse_args(argv)
    with workload_guard('regression'):
        readiness = check_readiness('regression')
        if not readiness['ready']:
            print('Regression preflight failed: ' + '; '.join(readiness['errors']))
            return 2
        print('Regression resource preflight passed; snapshot is not sustained stability proof.', flush=True)
        names = PUBLIC_SMOKE_TESTS if args.public_smoke else MODULES
        suite = unittest.defaultTestLoader.loadTestsFromNames(names)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    sys.exit(main())
