from locust import HttpUser, between, task
import uuid


class ApiUser(HttpUser):
    wait_time = between(0.2, 1.0)

    def on_start(self):
        # Lab-only identity. In staging, inject a short-lived test token from secret storage.
        self.tenant = f"load-{uuid.uuid4().hex[:8]}"

    @task
    def create_idempotent_operation(self):
        key = uuid.uuid4().hex
        with self.client.post(
            "/v1/operations",
            headers={"X-Tenant": self.tenant, "Idempotency-Key": key},
            json={"value": 5},
            name="POST /v1/operations",
            catch_response=True,
        ) as response:
            if response.status_code in {200, 429}:
                response.success()
            else:
                response.failure(f"unexpected status {response.status_code}")
