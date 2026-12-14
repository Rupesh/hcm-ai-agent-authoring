"""Conservative ATLAS effect overlay, shared by preflight and outcome journaling.

This is not an executor or permission grant. Unknown capture/update behavior stays
connected; command text and fixture data are never read into the journal.
"""


def option(command, name):
    values = []
    for index, value in enumerate(command):
        if value == name:
            values.append(command[index + 1] if index + 1 < len(command) else None)
        elif value.startswith(name + "="):
            values.append(value[len(name) + 1:])
    return values[0] if len(values) == 1 else None


def runtime_required(command):
    if not command or "--help" in command or command[0] == "help":
        return False
    op = command[0]
    if op in {"do-generate-workflow-test", "do-generate-app-test"}:
        # Only the explicit non-recording scaffold is assessed as local here.
        # Missing, repeated, inherited or other policies fail conservatively.
        return option(command, "--data-capture-policy") != "record-later"
    if op == "do-mask-test-data":
        return option(command, "--dry-run") != "true"
    return op in {
        "do-record-workflow-test", "do-record-app-test-data",
        "do-apply-workflow-test-data", "do-apply-app-test-data",
        "do-update-workflow-test", "do-update-app-test", "do-sync-app-tests",
    }
