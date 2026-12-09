"""
Account API Service Test Suite
"""
import os
import logging
from unittest import TestCase
from service import app, talisman
from service.common import status
from service.routes import ACCOUNTS

HTTPS_ENVIRON = {"wsgi.url_scheme": "https"}


class TestAccountService(TestCase):
    """Account Service Tests"""

    @classmethod
    def setUpClass(cls):
        """Run once before all tests"""
        app.config["TESTING"] = True
        app.config["DEBUG"] = False
        app.logger.setLevel(logging.CRITICAL)
        talisman.force_https = False

    def setUp(self):
        """Runs before each test"""
        ACCOUNTS.clear()
        self.client = app.test_client()

    def _create_accounts(self, count):
        """Factory method to create accounts in bulk"""
        accounts = []
        for idx in range(count):
            account = {
                "name": f"User {idx}",
                "email": f"user{idx}@example.com",
                "address": f"{idx} Main St",
                "phone_number": f"555-000{idx}",
                "date_joined": "2026-12-09",
            }
            resp = self.client.post(
                "/accounts",
                json=account,
                content_type="application/json",
            )
            self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
            accounts.append(resp.get_json())
        return accounts

    def test_index(self):
        """It should call the Home Page"""
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

    def test_health(self):
        """It should be healthy"""
        resp = self.client.get("/health")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.get_json()
        self.assertEqual(data["status"], "OK")

    def test_create_account(self):
        """It should Create a new Account"""
        account = {
            "name": "John Doe",
            "email": "john.doe@example.com",
            "address": "123 Main St",
            "phone_number": "555-1234",
            "date_joined": "2026-12-09",
        }
        resp = self.client.post(
            "/accounts",
            json=account,
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        location = resp.headers.get("Location", None)
        self.assertIsNotNone(location)
        new_account = resp.get_json()
        self.assertEqual(new_account["name"], account["name"])
        self.assertEqual(new_account["email"], account["email"])

    def test_bad_request(self):
        """It should not Create an Account when sending the wrong media type"""
        resp = self.client.post("/accounts", data="not json")
        self.assertEqual(resp.status_code, status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)

    def test_get_account(self):
        """It should Read a single Account"""
        account = self._create_accounts(1)[0]
        resp = self.client.get(
            f"/accounts/{account['id']}", content_type="application/json"
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.get_json()
        self.assertEqual(data["name"], account["name"])

    def test_get_account_not_found(self):
        """It should not Read an Account that is not found"""
        resp = self.client.get("/accounts/0")
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_get_account_list(self):
        """It should Get a list of Accounts"""
        self._create_accounts(5)
        resp = self.client.get("/accounts")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.get_json()
        self.assertEqual(len(data), 5)

    def test_update_account(self):
        """It should Update an existing Account"""
        test_account = self._create_accounts(1)[0]
        test_account["name"] = "Updated Name"
        resp = self.client.put(
            f"/accounts/{test_account['id']}", json=test_account
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        updated_account = resp.get_json()
        self.assertEqual(updated_account["name"], "Updated Name")

    def test_update_account_not_found(self):
        """It should not Update an Account that is not found"""
        resp = self.client.put("/accounts/0", json={})
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_account(self):
        """It should Delete an Account"""
        account = self._create_accounts(1)[0]
        resp = self.client.delete(f"/accounts/{account['id']}")
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)

    def test_security_headers(self):
        """It should return security headers"""
        resp = self.client.get("/", environ_overrides=HTTPS_ENVIRON)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        headers = {
            "X-Frame-Options": "SAMEORIGIN",
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": "default-src 'self'; object-src 'none'",
            "Referrer-Policy": "strict-origin-when-cross-origin",
        }
        for key, value in headers.items():
            self.assertEqual(resp.headers.get(key), value)

    def test_cors_security(self):
        """It should return a CORS header"""
        resp = self.client.get("/", environ_overrides=HTTPS_ENVIRON)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.headers.get("Access-Control-Allow-Origin"), "*")
