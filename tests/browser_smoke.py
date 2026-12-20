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
    # Lumi Premium: actual UI on desktop Chromium and iPhone WebKit.
    page.evaluate("kmGo('home')")
    expect(page.locator("#lm31Dashboard[data-premium-decorated='1']")).to_be_visible(timeout=15000)
    expect(page.locator("#lmPremiumNav")).to_be_visible()
    expect(page.locator(".bottomnav")).not_to_be_visible()
    expect(page.locator("#lumiGlobalMenu")).not_to_be_visible()
    expect(page.locator("#lm31Dashboard .lm31-tile")).to_have_count(6)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    page.locator("#lm31Dashboard [aria-label='Cài đặt giao diện']").click()
    expect(page.locator("#lumiAppearance")).to_be_visible()
    for palette in ["cream", "mint", "gold", "forest", "lumi"]:
        page.locator(f"#lumiAppearance [data-lm-palette='{palette}']").click()
        expect(page.locator("body")).to_have_attribute("data-lm-palette", palette)
    page.locator("#lumiAppearance [data-lm-palette='gold']").click()
    page.locator("#lumiAppearance [data-mode='dark']").click()
    assert "lmv2-dark" in page.locator("body").get_attribute("class")
    page.reload(wait_until="domcontentloaded")
    expect(page.locator("#lm31Dashboard[data-premium-decorated='1']")).to_be_visible(timeout=15000)
    expect(page.locator("body")).to_have_attribute("data-lm-palette", "gold")
    assert "lmv2-dark" in page.locator("body").get_attribute("class")
    page.locator("#lm31Dashboard .lm-p-search").click()
    page.locator("#lumiSearch input").fill("학교")
    expect(page.locator("#lumiSearch .lm-p-search-result").first).to_be_visible()
    page.locator("#lumiSearch .lm-p-dialog-head button").click()
    page.locator("#lm31Dashboard .lm31-tile", has_text="Hán Hàn").click()
    expect(page.locator("#lumiHanja")).to_be_visible()
    page.locator("#lumiHanja [data-close]").click()
    page.locator("#lmPremiumNav [data-page='study']").click()
    expect(page.locator("#view [data-premium-hanja]")).to_be_visible()
    page.locator("#lmPremiumNav [data-page='progress']").click()
    expect(page.locator("#view")).to_be_visible()
    page.locator("#lmPremiumNav [data-page='account']").click()
    expect(page.locator("#auth .lm-p-appearance")).to_be_visible()
    page.locator("#auth .lm-p-appearance").click()
    expect(page.locator("#lumiAppearance")).to_be_visible()
    page.locator("#lumiAppearance [data-mode='system']").click()
    page.locator("#lumiAppearance .lm-p-dialog-head button").click()
    # Simulate independent account preferences on the disposable test page; no external account writes.
    page.evaluate("""() => { account = {code:'TEST-A'}; window.dispatchEvent(new Event('focus')); }""")
    expect(page.locator("body")).to_have_attribute("data-lm-palette", "lumi")
    page.locator("#auth .lm-p-appearance").click()
    page.locator("#lumiAppearance [data-lm-palette='mint']").click()
    page.locator("#lumiAppearance .lm-p-dialog-head button").click()
    page.evaluate("""() => { account = {code:'TEST-B'}; window.dispatchEvent(new Event('focus')); }""")
    expect(page.locator("body")).to_have_attribute("data-lm-palette", "lumi")
    page.evaluate("""() => { account = {code:'TEST-A'}; window.dispatchEvent(new Event('focus')); }""")
    expect(page.locator("body")).to_have_attribute("data-lm-palette", "mint")
    page.evaluate("""() => { account = null; window.dispatchEvent(new Event('focus')); }""")
    expect(page.locator("body")).to_have_attribute("data-lm-palette", "gold")

    assert not errors, errors
    print(name + ": passed")
    context.close()
    browser.close()

with sync_playwright() as p:
    test_browser(p.chromium, "Chromium desktop", {"viewport":{"width":1280,"height":800}})
    test_browser(p.webkit, "WebKit mobile", p.devices["iPhone 13"])
