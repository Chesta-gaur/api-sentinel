def _compare_expected_json(expected, actual, path="response"):
    failures = []

    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            return [f"Field '{path}' is not a JSON object"]
        for key, expected_value in expected.items():
            field_path = f"{path}.{key}" if path else str(key)
            if key not in actual:
                failures.append(f"Field '{field_path}' is missing")
                continue
            failures.extend(
                _compare_expected_json(expected_value, actual[key], field_path)
            )
        return failures

    if expected != actual:
        failures.append(f"Field '{path}' value mismatch")
    return failures


def validate_response(response, test_case, response_time_ms):
    failures = []

    if response.status_code != test_case.expected_status_code:
        failures.append("Status code mismatch")

    if test_case.expected_response is not None:
        try:
            actual_body = response.json()
            failures.extend(
                _compare_expected_json(test_case.expected_response, actual_body)
            )
        except ValueError:
            failures.append("Response is not valid JSON")

    for key, expected_value in (test_case.expected_headers or {}).items():
        actual_value = response.headers.get(key)
        if actual_value is None:
            failures.append(f"Header '{key}' is missing")
            continue

        actual_text = actual_value.strip()
        expected_text = str(expected_value).strip()
        if key.lower() == "content-type":
            actual_text = actual_text.split(";", 1)[0].strip().lower()
            expected_text = expected_text.split(";", 1)[0].strip().lower()
        if actual_text != expected_text:
            failures.append(f"Header '{key}' value mismatch")

    maximum = test_case.max_response_time_ms
    if maximum is not None and response_time_ms > maximum:
        failures.append("Response time exceeded the configured limit")

    return failures
