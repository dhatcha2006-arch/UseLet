from flask import jsonify


def success_response(message="Success", data=None, status_code=200):
    payload = {"success": True, "message": message}
    if data is not None:
        payload["data"] = data
    return jsonify(payload), status_code


def error_response(message="An error occurred", errors=None, status_code=400):
    return (
        jsonify(
            {
                "success": False,
                "message": message,
                "errors": errors or {},
            }
        ),
        status_code,
    )
