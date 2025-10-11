import pytest
from playwright.sync_api import Page

BASE_URL = "http://127.0.0.1:8000/"

@pytest.mark.django_db
def test_index_page_loads(live_server, page: Page):
    # Visit ISS passes page
    page.goto(f"{live_server.url}/")

    # Assert page title
    assert "ISS Overpass Events" in page.title()

    # Ensure table exists
    table = page.locator("table[aria-label='ISS passes']")
    assert table.is_visible()

    # Check that table has headers
    headers = table.locator("th")
    assert headers.count() == 6

    # Check <h1> text
    heading = page.locator("h1")
    assert heading.inner_text() == "ISS Overpass Events"

@pytest.mark.django_db
def test_filter_by_location(live_server, page: Page):
    page.goto(f"{live_server.url}/")
    page.pause()

    # Select Chennai from dropdown
    page.select_option("#location", "Chennai")
    page.click("button[type=submit]")

    # Assert that only Chennai rows are shown
    rows = page.locator("tbody tr td:first-child")
    assert rows.count() > 0
    for i in range(rows.count()):
        assert rows.nth(i).inner_text() == "Chennai"
