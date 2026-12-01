"""
locustfile.py - one virtual user of the practice shop.

Run it by hand:
    locust -f locustfile.py --host http://127.0.0.1:8000
and open http://localhost:8089 , or use run_levels.py for the repeatable run.
"""
import random

from locust import HttpUser, between, task

from workload import ITEM_IDS, THINK_MAX, THINK_MIN, WEIGHTS


def check(resp):
    """A request is only good if the status is 200 AND the body says ok."""
    if resp.status_code != 200:
        resp.failure(f"status {resp.status_code}")
    elif not resp.json().get("ok"):
        resp.failure("body is not ok")


class ShopUser(HttpUser):
    # Think time: without it one virtual user generates the load of ~20 real ones.
    wait_time = between(THINK_MIN, THINK_MAX)

    @task(WEIGHTS["list"])
    def list_items(self):
        with self.client.get("/items", name="GET /items", catch_response=True) as r:
            check(r)

    @task(WEIGHTS["detail"])
    def view_item(self):
        item_id = random.choice(ITEM_IDS)
        # name= groups the requests; without it every id is a separate row
        with self.client.get(f"/items/{item_id}", name="GET /items/[id]",
                             catch_response=True) as r:
            check(r)

    @task(WEIGHTS["report"])
    def report(self):
        with self.client.get("/report", name="GET /report", catch_response=True) as r:
            check(r)
