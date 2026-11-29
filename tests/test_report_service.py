from datetime import date

from src.report_service import CourseDelivery, delivery_state, report_html


def test_deadline_decision_is_visible_in_the_report() -> None:
    delivery = CourseDelivery("Python APIs", "Mina", date(2026, 10, 20), False)
    assert delivery_state(delivery, date(2026, 10, 21)) == "overdue"
    assert "overdue" in report_html([delivery], date(2026, 10, 21))
