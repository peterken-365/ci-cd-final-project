"""
Account Service

This microservice handles the lifecycle of Accounts
"""
from flask import jsonify, request, make_response, abort, url_for
from service.common import status  # HTTP Status Codes
from . import app

ACCOUNTS = {}


############################################################
# Health Endpoint
############################################################
@app.route("/health")
def health():
    """Health Status"""
    return jsonify(dict(status="OK")), status.HTTP_200_OK


############################################################
# GET INDEX
############################################################
@app.route("/")
def index():
    """Root URL response"""
    return (
        jsonify(
            name="Account REST API Service",
            version="1.0",
            paths=url_for("list_accounts", _external=True),
        ),
        status.HTTP_200_OK,
    )


############################################################
# CREATE A NEW ACCOUNT
############################################################
@app.route("/accounts", methods=["POST"])
def create_accounts():
    """Creates an Account"""
    app.logger.info("Request to create an Account")
    check_content_type("application/json")
    data = request.get_json()
    account_id = len(ACCOUNTS) + 1
    account = {
        "id": account_id,
        "name": data.get("name"),
        "email": data.get("email"),
        "address": data.get("address"),
        "phone_number": data.get("phone_number"),
        "date_joined": data.get("date_joined"),
    }
    ACCOUNTS[account_id] = account
    location_url = url_for("get_accounts", account_id=account_id, _external=True)
    return make_response(
        jsonify(account), status.HTTP_201_CREATED, {"Location": location_url}
    )


############################################################
# LIST ALL ACCOUNTS
############################################################
@app.route("/accounts", methods=["GET"])
def list_accounts():
    """Returns all of the Accounts"""
    app.logger.info("Request for account list")
    results = list(ACCOUNTS.values())
    return jsonify(results), status.HTTP_200_OK


############################################################
# READ AN ACCOUNT
############################################################
@app.route("/accounts/<int:account_id>", methods=["GET"])
def get_accounts(account_id):
    """Reads an Account"""
    app.logger.info("Request for account with id: %s", account_id)
    account = ACCOUNTS.get(account_id)
    if not account:
        abort(
            status.HTTP_404_NOT_FOUND,
            f"Account with id [{account_id}] could not be found.",
        )
    return jsonify(account), status.HTTP_200_OK


############################################################
# UPDATE AN EXISTING ACCOUNT
############################################################
@app.route("/accounts/<int:account_id>", methods=["PUT"])
def update_accounts(account_id):
    """Updates an Account"""
    app.logger.info("Request to update an account with id: %s", account_id)
    account = ACCOUNTS.get(account_id)
    if not account:
        abort(
            status.HTTP_404_NOT_FOUND,
            f"Account with id [{account_id}] could not be found.",
        )
    data = request.get_json()
    account.update(
        {
            "name": data.get("name", account["name"]),
            "email": data.get("email", account["email"]),
            "address": data.get("address", account["address"]),
            "phone_number": data.get("phone_number", account["phone_number"]),
            "date_joined": data.get("date_joined", account["date_joined"]),
        }
    )
    return jsonify(account), status.HTTP_200_OK


############################################################
# DELETE AN ACCOUNT
############################################################
@app.route("/accounts/<int:account_id>", methods=["DELETE"])
def delete_accounts(account_id):
    """Deletes an Account"""
    app.logger.info("Request to delete an account with id: %s", account_id)
    if account_id in ACCOUNTS:
        del ACCOUNTS[account_id]
    return "", status.HTTP_204_NO_CONTENT


############################################################
#  U T I L I T Y   F U N C T I O N S
############################################################
def check_content_type(media_type):
    """Checks that the media type is correct"""
    content_type = request.headers.get("Content-Type")
    if content_type and content_type == media_type:
        return
    app.logger.error("Invalid Content-Type: %s", content_type)
    abort(
        status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
        f"Content-Type must be {media_type}",
    )
