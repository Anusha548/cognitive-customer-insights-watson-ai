"""Run a local V7 smoke test. Optional --capture refreshes README assets."""

import argparse
import csv
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parent


def check(page, tmp, capture):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto((ROOT / "docs/index.html").as_uri())

    def el(key):
        return page.locator("#" + key)

    def download(key):
        with page.expect_download() as event:
            el(key).click()
        path = tmp / event.value.suggested_filename
        event.value.save_as(path)
        return path

    def metrics(*values):
        expect(el("kpis").locator("b")).to_have_text(list(values))

    metrics("1,000", "97", "14,876", "406")
    if capture:
        (ROOT / "examples").mkdir(exist_ok=True)
        page.screenshot(path=ROOT / "examples/company.png")
    el("next").click()
    expect(el("pages")).to_contain_text("Page 2 ")
    el("query").fill("DEMO-0001")
    page.locator("#rows button").click()
    expect(el("profile")).to_contain_text("DEMO-0001")
    el("close").click()
    el("query").fill("no-match")
    expect(el("summary")).to_be_disabled()
    el("clear").click()
    el("priority").select_option(label="Higher")
    with download("csvout").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 97 and all(r["priority"] == "Higher" for r in rows)
    assert "feedback" not in rows[0]
    pdf = download("summary").read_bytes()
    assert pdf.startswith(b"%PDF-")
    if capture:
        (ROOT / "examples/higher-priority.pdf").write_bytes(pdf)
    el("file").set_input_files(download("template"))
    expect(el("notice")).to_contain_text("Identical profiles")
    metrics("1,000", "97", "14,876", "406")
    for key, values in [
        ("small", ("100", "8", "16,024", "47")),
        ("complaints", ("25", "2", "19,149", "25")),
    ]:
        path = download(key)
        el("file").set_input_files(path)
        expect(el("receipt")).to_contain_text(path.name)
        expect(el("notice")).to_contain_text("Dashboard updated")
        metrics(*values)
        if key == "small":
            expect(el("receipt")).to_contain_text("1,000 → 100")
        # These built-in samples have one record per line.
        lines = path.read_bytes().splitlines()

        def upload(name, records):
            el("file").set_input_files(
                dict(name=name, mimeType="text/csv", buffer=b"\n".join(records))
            )

        upload("reverse.csv", lines[:1] + lines[:0:-1])
        expect(el("notice")).to_contain_text("Identical profiles")
        upload("duplicate.csv", lines + lines[1:2])
        expect(el("notice")).to_contain_text("Duplicate customer ID")
        expect(el("receipt")).to_contain_text("reverse.csv")
        metrics(*values)
    el("restore").click()
    expect(el("receipt")).to_be_empty()
    metrics("1,000", "97", "14,876", "406")
    el("single").click()
    expect(el("metrics")).to_contain_text("No feedback")
    if capture:
        page.screenshot(path=ROOT / "docs/dashboard.png", full_page=True)
    page.locator('[data-tab="evaluation"]').click()
    if capture:
        page.screenshot(path=ROOT / "docs/evaluation.png", full_page=True)
    page.locator('[data-tab="insights"]').click()
    el("sample").select_option(label="Customer 1")
    expect(el("metrics")).to_contain_text("26,124.88")
    el("portfolio").click()
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", action="store_true")
    args = parser.parse_args()
    with sync_playwright() as pw, TemporaryDirectory() as tmp:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        page = browser.new_page(viewport={"width": 1360, "height": 920}, locale="en-US")
        check(page, Path(tmp), args.capture)
        browser.close()
    print("V7 browser checks passed.")
