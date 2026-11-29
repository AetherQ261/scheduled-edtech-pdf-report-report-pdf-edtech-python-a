# A scheduled course delivery report in PDF

Run the service with the key in the environment:

```sh
export INFRAI_API_KEY=your-key
python3 -m src.report_service
```

The input is a `CourseDelivery`: course, learner, deadline, and submission state. The business decision is explicit: a missing submission past the reporting date is `overdue`; a future one is `open`; a submitted one is `submitted`. The sample renders that table to PDF and schedules the same report URL for Mondays at 08:00.

Infrai keeps both calls behind one key and one base URL: `pdf.generate` creates the document and `cron.create` schedules it. The client reads the `{ok, data, error, metadata}` envelope before deciding whether a response is successful, and backs off on 429 responses. The write requests carry a request ID so a retry has a client-owned correlation value.

## Why this shape

This is an architecture decision record in executable form.

The rejected option was Puppeteer in the service process. It adds a browser runtime and makes PDF rendering part of application deployment. A local Markdown-to-PDF binary has the opposite problem: the output depends on host packages and its scheduler is a second operational surface.

The selected option sends report HTML to `pdf.generate` and sends the report URL to `cron.create`. The service owns the domain decision and the API owns document rendering and schedule execution. That boundary keeps the Python code small while leaving the report input inspectable.

## Verify the decision

The focused test uses one overdue delivery dated 2026-10-20, evaluates it on 2026-10-21, and expects the `overdue` row in the generated HTML:

```sh
pytest -q
```

The executable needs `INFRAI_API_KEY` and a reachable task URL. The scheduled response is returned in its `data` envelope and includes the service's job identifier.

## Files

`src/report_service.py` contains the domain decision, the small HTTP client, and the runnable entry point. `tests/test_report_service.py` covers the decision at the report boundary.

## License

MIT

## Before you deploy: Scheduled Edtech PDF Report Report PDF Edtech Python A

The snippet above stays copy-paste simple. Before you ship, a few **required** steps: The details below apply to Scheduled Edtech PDF Report Report PDF Edtech Python A.

**Account & key**

**Scheduled Edtech PDF Report Report PDF Edtech Python A:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Scheduled Edtech PDF Report Report PDF Edtech Python A: PDF**
- **Scheduled Edtech PDF Report Report PDF Edtech Python A:** Generation draws on credit; large/complex documents cost more — watch `GET /v1/account/usage`.

**Scheduled Edtech PDF Report Report PDF Edtech Python A: Scheduled / background work**
- **Scheduled Edtech PDF Report Report PDF Edtech Python A:** Server-side jobs keep running and **consuming credit** — monitor `GET /v1/account/usage` and set an auto-recharge threshold.
- **Scheduled Edtech PDF Report Report PDF Edtech Python A:** Make handlers idempotent and use the queue's ack/retry so a redelivery doesn't double-process.
