"""Optional developer check using an already available Playwright browser."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harvest import Trial
from playwright.sync_api import sync_playwright, expect


def check(browser, url):
    context = browser.new_context(viewport=dict(width=1280, height=720))
    errors = []
    context.on("weberror", lambda error: errors.append(str(error.error)))
    desk = context.new_page()
    desk.goto(url)
    pages = {}
    for name in ("Owner", "Ann", "Ben", "Cas", "Hall"):
        with context.expect_page() as opened:
            desk.locator("a").filter(has_text=name).first.click()
        pages[name] = opened.value
    ann, ben, cas, owner, hall = [pages[name] for name in ("Ann", "Ben", "Cas", "Owner", "Hall")]
    expect(hall.locator("main div")).to_have_count(30)
    expect(owner.locator("#standings div")).to_have_count(30)
    for page in (ann, ben, cas):
        page.set_viewport_size(dict(width=375, height=740))
        expect(page.locator("#houses button")).to_have_count(30)
        assert page.evaluate("document.body.scrollWidth <= innerWidth")
    def score(page, house, award, number):
        page.locator(f'[data-house="{house}"]').click()
        page.locator(f'[data-award="{award}"]').click()
        page.locator("#send").click()
        expect(page.locator("#receipt")).to_contain_text("Saved entry " + str(number))
    score(ann, 5, "hand", 1)
    score(ben, 5, 3, 2)
    expect(hall.locator(".first")).to_have_text("#56")
    score(cas, 4, "rake", 3)
    expect(hall.locator(".first")).to_have_count(0)
    expect(ben.locator(".remove")).to_have_count(0)
    expect(cas.locator(".remove")).to_have_count(0)
    ann.get_by_label("Remove entry 3").click()
    expect(ann.locator("#delta")).to_contain_text("0 → 6")
    ann.locator("#confirm").click()
    expect(hall.locator(".first")).to_have_text("#56")
    owner.get_by_label("Remove entry 1").click()
    expect(owner.locator("#delta")).to_contain_text("6 → 3")
    owner.locator("#confirm").click()
    expect(hall.locator(".first")).to_have_text("#53")
    ben.reload()
    expect(ben.locator(".removed")).to_have_count(2)
    assert not errors, errors
    context.close()


if __name__ == "__main__":
    trial = Trial(":memory:", 0, 0)
    trial.start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            check(browser, trial.url)
            browser.close()
            print("Five-window check passed.")
    finally:
        trial.stop()
