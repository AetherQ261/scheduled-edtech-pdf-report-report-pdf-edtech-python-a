from __future__ import annotations

import json
import os
import time
import uuid
from dataclasses import dataclass
from datetime import date
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.status = status


class InfraiClient:
    def __init__(self, key: str, base_url: str = "https://api.infrai.cc/v1") -> None:
        self.key = key
        self.base_url = base_url.rstrip("/")

    def _post(self, path: str, body: dict[str, Any]) -> dict[str, Any]:
        payload = json.dumps(body).encode("utf-8")
        for attempt in range(4):
            request = Request(
                self.base_url + path,
                data=payload,
                headers={
                    "Authorization": f"Bearer {self.key}",
                    "Content-Type": "application/json",
                    "X-Request-ID": str(uuid.uuid4()),
                },
                method="POST",
            )
            try:
                with urlopen(request, timeout=30) as response:
                    status = response.status
                    headers = response.headers
                    raw = response.read()
            except HTTPError as error:
                status = error.code
                headers = error.headers
                raw = error.read()
            except URLError as error:
                if attempt == 3:
                    raise RuntimeError(f"transport error: {error.reason}") from error
                time.sleep(2**attempt)
                continue

            envelope = json.loads(raw.decode("utf-8"))
            if not envelope.get("ok"):
                detail = envelope.get("error", {})
                code = detail.get("code", "REQUEST_REJECTED")
                if status == 429 and attempt < 3:
                    retry_after = headers.get("Retry-After")
                    delay = int(retry_after) if retry_after and retry_after.isdigit() else 2**attempt
                    time.sleep(delay)
                    continue
                raise InfraiError(code, detail, status)
            if status >= 500 and attempt < 3:
                time.sleep(2**attempt)
                continue
            return envelope
        raise RuntimeError("request retries exhausted")

    def generate_report(self, html: str) -> dict[str, Any]:
        return self._post("/v1/pdf/generate", {
            "html": html,
            "page_size": "A4",
            "orientation": "portrait",
            "store": True,
        })

    def schedule_report(self, task_url: str, cron_expr: str) -> dict[str, Any]:
        return self._post("/v1/cron/create", {"cron_expr": cron_expr, "task": task_url})


@dataclass(frozen=True)
class CourseDelivery:
    course: str
    learner: str
    deadline: date
    submitted: bool


def delivery_state(delivery: CourseDelivery, today: date) -> str:
    if delivery.submitted:
        return "submitted"
    if delivery.deadline < today:
        return "overdue"
    return "open"


def report_html(deliveries: list[CourseDelivery], today: date) -> str:
    rows = "".join(
        f"<tr><td>{d.course}</td><td>{d.learner}</td><td>{d.deadline}</td>"
        f"<td>{delivery_state(d, today)}</td></tr>"
        for d in deliveries
    )
    return (
        "<html><body><h1>Course delivery report</h1>"
        f"<p>As of {today}</p><table><tr><th>Course</th><th>Learner</th>"
        f"<th>Deadline</th><th>Status</th></tr>{rows}</table></body></html>"
    )


def run() -> dict[str, Any]:
    key = os.environ.get("INFRAI_API_KEY")
    if not key:
        raise SystemExit("set INFRAI_API_KEY first")
    client = InfraiClient(key)
    deliveries = [CourseDelivery("Python APIs", "Mina", date(2026, 10, 30), False)]
    html = report_html(deliveries, date.today())
    pdf = client.generate_report(html)
    schedule = client.schedule_report("https://example.test/reports/course-delivery", "0 8 * * 1")
    return {"pdf": pdf["data"], "schedule": schedule["data"]}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
