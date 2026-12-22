from datetime import datetime, timezone

from app.models.api_endpoint import APIEndpoint
from app.models.environment import Environment
from app.models.test_result import TestResult
from app.models.test_run import TestRun
from app.services.execution_service import execute_api_test, redact_response_body


def execute_test_cases(db, test_cases, name):
    started_at = datetime.now(timezone.utc).replace(tzinfo=None)
    test_run = TestRun(
        name=name,
        status="running",
        total_tests=len(test_cases),
        passed_tests=0,
        failed_tests=0,
        started_at=started_at,
    )
    db.add(test_run)
    executions = []

    try:
        db.flush()
        for test_case in test_cases:
            api_endpoint = (
                db.query(APIEndpoint)
                .filter(APIEndpoint.id == test_case.api_endpoint_id)
                .first()
            )
            if api_endpoint is None:
                execution = _missing_relation(test_case, "API endpoint not found")
            else:
                environment = (
                    db.query(Environment)
                    .filter(Environment.id == api_endpoint.environment_id)
                    .first()
                )
                if environment is None:
                    execution = _missing_relation(test_case, "Environment not found")
                else:
                    execution = execute_api_test(api_endpoint, environment, test_case)

            execution["test_run_id"] = test_run.id
            test_result = TestResult(
                test_run_id=test_run.id,
                test_case_id=test_case.id,
                status="PASS" if execution["passed"] else "FAIL",
                expected_status_code=execution["expected_status_code"],
                actual_status_code=execution["actual_status_code"],
                response_time_ms=execution["response_time_ms"],
                response_body=redact_response_body(execution["response_body"]),
                error_message=execution["error"] or (
                    "; ".join(execution["failures"])
                    if execution["failures"]
                    else None
                ),
            )
            db.add(test_result)
            test_run.passed_tests += int(execution["passed"])
            test_run.failed_tests += int(not execution["passed"])
            executions.append(execution)

        test_run.status = "completed"
        test_run.completed_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.commit()
        db.refresh(test_run)
        return test_run, executions
    except Exception:
        db.rollback()
        raise


def _missing_relation(test_case, message):
    return {
        "test_run_id": 0,
        "test_case_id": test_case.id,
        "passed": False,
        "expected_status_code": test_case.expected_status_code,
        "actual_status_code": None,
        "response_time_ms": None,
        "response_body": None,
        "error": message,
        "failures": [message],
    }
