"""Assumption checks table and its one-click fixes in the browser."""
import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.e2e


def open_module(page, mid):
    page.evaluate("id => { location.hash = id; }", mid)
    expect(page.locator(".nav-item.active")).to_have_attribute("data-id", mid)


def analyse(page):
    page.locator("#runBtn").click()
    expect(page.locator("#out h2")).not_to_be_empty()


def test_rbd_example_shows_assumption_checks(app_page):
    open_module(app_page, "rbd")
    analyse(app_page)
    sec = app_page.locator("#out section", has=app_page.locator("h3", has_text="Assumption checks"))
    expect(sec).to_be_visible()
    expect(sec).to_contain_text("Shapiro-Wilk")
    expect(sec).to_contain_text("Levene")
    expect(sec).to_contain_text("Bartlett")


def test_failed_check_offers_fixes_that_carry_the_data(app_page):
    open_module(app_page, "crd")
    box = app_page.locator("#formCard textarea[name=data]")
    box.fill("10\t20\t30\n10.1\t20.2\t31\n9.9\t19.8\t29\n10.0\t20.1\t30.5\n10.05\t19.9\t120")
    analyse(app_page)
    fix = app_page.locator("#out .assume-fix")
    expect(fix).to_be_visible()
    fix.get_by_role("button", name="Use a non-parametric test").click()
    expect(app_page.locator(".nav-item.active")).to_have_attribute("data-id", "kruskal")
    expect(app_page.locator("#formCard textarea[name=data]")).to_have_value(
        "10\t20\t30\n10.1\t20.2\t31\n9.9\t19.8\t29\n10.0\t20.1\t30.5\n10.05\t19.9\t120")


def test_pooled_offers_no_fix_that_would_lose_its_environments(app_page):
    open_module(app_page, "pooled")
    box = app_page.locator("#formCard textarea[name=data]")
    box.fill("10 11 10 11\n12 13 12 13\n14 15 14 90\n\n10 12 11 10\n13 12 13 14\n15 14 16 15")
    analyse(app_page)
    sec = app_page.locator("#out section", has=app_page.locator("h3", has_text="Assumption checks"))
    expect(sec).to_contain_text("Check")
    expect(sec.locator("[data-act=fix-transform], [data-act=fix-nonpar]")).to_have_count(0)
