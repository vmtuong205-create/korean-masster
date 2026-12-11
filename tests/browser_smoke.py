from playwright.sync_api import sync_playwright, expect

BASE = "http://127.0.0.1:8000"

def test_browser(engine, name, options):
    browser = engine.launch()
    context = browser.new_context(**options)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(BASE, wait_until="domcontentloaded")
    page.wait_for_function("typeof kmGo === 'function' && typeof lv2Journey === 'function'")
    page.locator("body").evaluate("(el) => el.classList.add('lmv2-dark')")
    for route, selector in [("journey", ".lmv2-path button"), ("phrases", "#lm26PhraseList article"), ("ai", "#lm26AIStatus"), ("study", ".lm24-grid button"), ("practice", ".lm24-grid button")]:
        page.evaluate("(r) => kmGo(r)", route)
        expect(page.locator(selector).first).to_be_visible(timeout=15000)
    page.evaluate("kmGo('journey')")
    button = page.locator(".lmv2-path button").first
    expect(button).to_be_visible()
    styles = button.evaluate("(el) => ({fg:getComputedStyle(el).color,bg:getComputedStyle(el).backgroundColor})")
    assert styles["fg"] != styles["bg"], styles
    page.evaluate("kmGo('phrases')")
    page.locator("#lm26Search").fill("예약")
    expect(page.locator("#lm26PhraseList article").first).to_be_visible()
    assert not errors, errors
    print(name + ": passed")
    context.close()
    browser.close()

with sync_playwright() as p:
    test_browser(p.chromium, "Chromium desktop", {"viewport":{"width":1280,"height":800}})
    test_browser(p.webkit, "WebKit mobile", p.devices["iPhone 13"])
