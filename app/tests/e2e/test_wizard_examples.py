"""Which-test wizard, example links and gallery, and the row-order preview for grid designs."""
import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.e2e


def choose(page, label):
    page.locator(".wiz-opt", has_text=label).first.click()


def test_wizard_rbd_path(app_page, live_server):
    app_page.goto(live_server + "/#which-test")
    expect(app_page.locator("#wizHead")).to_have_text("What are you comparing or studying?")
    choose(app_page, "Treatment means from an experiment")
    expect(app_page.locator("#wizHead")).to_be_focused()
    choose(app_page, "One factor, replications in blocks")
    choose(app_page, "No, all plots have a value")
    expect(app_page.locator(".wiz-rec[href='#rbd']")).to_be_visible()
    app_page.locator("[data-wiz-back]").click()
    expect(app_page.locator("#wizHead")).to_have_text("Are any plots missing?")
    app_page.locator(".wiz-opt", has_text="Yes").click()
    app_page.locator(".wiz-rec[href='#missrbd']").click()
    expect(app_page.locator("#formCard h2")).to_have_text("RBD with Missing Plots")


def test_wizard_ranks_path_to_mann_whitney(app_page, live_server):
    app_page.goto(live_server + "/#which-test")
    choose(app_page, "A single sample or two groups")
    choose(app_page, "Ranks, scores or skewed data")
    choose(app_page, "Two independent groups")
    link = app_page.locator(".wiz-rec[href='#mannwhitney']")
    expect(link).to_be_visible()
    link.click()
    expect(app_page.locator("#formCard h2")).to_have_text("Mann-Whitney U Test")


def test_example_link_runs_and_cleans_url(app_page, live_server):
    app_page.goto(live_server + "/#rbd?example=1")
    expect(app_page.locator("#out h2")).not_to_be_empty()
    assert "example" not in app_page.url


def test_gallery_open_example(app_page, live_server):
    app_page.goto(live_server + "/#examples")
    expect(app_page.locator(".ex-card").first).to_be_visible()
    app_page.locator(".ex-card a[href='#rbd?example=1']").click()
    expect(app_page.locator("#out h2")).not_to_be_empty()


def test_factorial_row_order_preview(app_page, live_server):
    app_page.goto(live_server + "/#factorial")
    expect(app_page.locator("#rowPreview")).to_contain_text("Row 1 = A1 B1")
    expect(app_page.locator("#rowPreview")).to_contain_text("Row 2 = A1 B2")
    expect(app_page.locator("#rowPreview")).to_contain_text("Row 4 = A2 B1")
    app_page.locator("#f_levels").fill("2, 2")
    expect(app_page.locator("#rowPreview")).to_contain_text("6 rows pasted, but 2 × 2 = 4")
    app_page.locator("#f_data").fill("20\t22\t21\n24\t25\t23\n27\t26\t28\n22\t23\t21")
    expect(app_page.locator("#rowPreview")).not_to_contain_text("Check:")
