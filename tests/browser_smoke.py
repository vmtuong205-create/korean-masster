import os
import uuid
from playwright.sync_api import sync_playwright, expect

BASE = "https://127.0.0.1:8000"

def test_browser(engine, name, options):
    browser = engine.launch()
    context = browser.new_context(ignore_https_errors=True, **options)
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
    # Actual click/back/refresh coverage. A hash change must show the target page,
    # not silently fall through to the previous (legacy) home screen.
    page.locator("#auth button", has_text="Đóng").click()
    home = page.locator("#lm31Dashboard[data-premium-decorated='1']")
    expect(home).to_be_visible()
    nav = page.locator("#lmPremiumNav")
    view = page.locator("#view")

    def go(section):
        nav.locator(f"[data-page='{section}']").click()
        if section == "home":
            expect(home).to_be_visible()
        else:
            expect(view).to_be_visible()

    def open_and_check(locator, route, heading):
        locator.click()
        expect(page).to_have_url(BASE + "/#" + route)
        expect(view).to_be_visible()
        expect(view.get_by_role("heading", name=heading, exact=False).first).to_be_visible()
        expect(home).not_to_be_visible()

    open_and_check(home.get_by_role("button", name="Kế hoạch ›", exact=True),
                   "daily-plan", "Lộ trình hôm nay")
    view.locator("#lm40GoalCount").select_option("15")
    expect(view.get_by_text("0/15 câu đúng hôm nay")).to_be_visible()
    page.reload(wait_until="domcontentloaded")
    expect(view.get_by_role("heading", name="Lộ trình hôm nay", exact=False)).to_be_visible()
    expect(view.locator("#lm40GoalCount")).to_have_value("15")
    expect(view.locator("#lm40Adaptive")).to_be_visible()
    view.locator("#lm40AdaptiveLevel").select_option("2")
    expect(view.locator("#lm40AdaptiveLevel")).to_have_value("2")
    view.locator("#lm40AdaptiveLevel").select_option("0")
    # Inject test-only practice records via the same account-local store.
    term = page.evaluate("""() => {
        const term=lv2Pool()[0][0], day=lv2Day();
        const base=lv2Load();
        base.results=['meaning','listen','sentence'].flatMap(mode=>Array.from({length:3},()=>({day,mode,term,level:level+1,ok:mode!=='listen'})));
        lv2Store(base);kmRoute();return term;
    }""")
    expect(view.locator("#lm40Adaptive")).to_contain_text("Ưu tiên: Nghe nhận diện")
    expect(view.locator("#lm40Adaptive")).to_contain_text(term)
    view.get_by_role("button",name="Luyện theo điểm yếu").click()
    expect(view.get_by_role("heading",name="Nghe và chọn từ đúng")).to_be_visible()
    assert page.evaluate("lv2Quiz.cards[0][0]") == term
    page.evaluate("() => {const o=lv2Load();o.results=[];lv2Store(o)}")
    go("home")
    open_and_check(home.get_by_role("button", name="Ôn lỗi sai", exact=False),
                   "mistakes", "Sổ tay lỗi sai")
    view.locator("select").select_option("2")
    expect(view.get_by_role("heading", name="Sổ tay lỗi sai", exact=False)).to_be_visible()
    view.locator("select").select_option("0")
    go("study")
    grid = view.locator(".lm24-grid")
    for label, route, heading in [
        ("Excel", "topik/1/learn/6", "Kho bài Excel"),
        ("Lộ trình", "journey", "Lộ trình TOPIK"),
        ("Sổ tay & tra cứu", "notebook", "Sổ tay"),
        ("Mẫu câu giao tiếp", "phrases", "Mẫu câu giao tiếp"),
        ("Kế hoạch hôm nay", "daily-plan", "Lộ trình hôm nay"),
        ("Tiếng Hàn thực tế", "real-korean", "Tiếng Hàn thực tế"),
    ]:
        open_and_check(grid.get_by_role("button", name=label, exact=False), route, heading)
        if route == "real-korean":
            view.locator(".lm40-cards button").nth(1).click()
            expect(view.locator("#lm40Topic .lm40-phrase").first).to_be_visible()
        go("study")
    grid.get_by_role("button", name="Ôn tập & luyện kỹ năng", exact=False).click()
    expect(view.get_by_role("heading", name="Luyện tập", exact=True)).to_be_visible()
    open_and_check(grid.get_by_role("button", name="Trò chơi", exact=False),
                   "games", "Trò chơi tiếng Hàn")
    go("home")
    home.get_by_role("button", name="Luyện nghe", exact=True).click()
    expect(view.get_by_role("heading", name="Phòng luyện nghe TOPIK", exact=False)).to_be_visible()
    view.locator("select").first.select_option("2")
    expect(page).to_have_url(BASE + "/#topik/2/learn/9")
    expect(view.get_by_role("heading", name="Phòng luyện nghe TOPIK", exact=False)).to_be_visible()
    view.locator("select").first.select_option("1")
    expect(page).to_have_url(BASE + "/#topik/1/learn/9")
    view.get_by_role("button", name="Chính tả", exact=True).click()
    expect(view.get_by_role("heading", name="Phòng luyện nghe TOPIK", exact=False)).to_be_visible()
    go("progress")
    open_and_check(grid.get_by_role("button", name="Báo cáo tuần", exact=False),
                   "weekly-report", "Báo cáo tuần")
    expect(view.locator(".lm40-week")).to_be_visible()
    page.go_back(wait_until="domcontentloaded")
    expect(view.get_by_role("heading", name="Tiến độ", exact=True)).to_be_visible()
    go("ai")
    expect(view.locator(".lm27-ai-banner")).to_be_visible()
    open_and_check(grid.get_by_role("button", name="Hội thoại theo tình huống", exact=False),
                   "situations", "Gia sư AI theo tình huống")
    go("home")
    nav.locator("[data-page='account']").click()
    expect(page.locator("#authForm")).to_be_visible()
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

    # Sign in with an isolated CI-only account and exercise learner/admin controls.
    # Never create or elevate a user on a production database.
    if os.environ.get("LUMORA_TEST_DATABASE") == "1":
        username = "browser_" + uuid.uuid4().hex[:12]
        password = "Browser-test-only-2026!"
        result = page.request.post(BASE + "/api/register", data={
            "username": username, "email": username + "@example.invalid",
            "name": "Browser smoke test", "password": password})
        assert result.ok, result.text()
        page.locator("#auser").fill(username)
        page.locator("#apass").fill(password)
        page.locator("#authForm button[type=submit]").click()
        expect(home).to_be_visible(timeout=15000)
        nav.locator("[data-page='account']").click()
        expect(page.locator("#auth .lm53-profile")).to_be_visible()
        expect(nav).to_be_visible()
        page.reload(wait_until="domcontentloaded")
        expect(page.locator("#auth .lm53-profile")).to_be_visible(timeout=15000)
        expect(nav).to_be_visible()
        page.locator("#auth button", has_text="Giọng đọc & tốc độ").click()
        expect(page.locator("#kmVoiceMode")).to_be_visible()
        page.locator("#kmVoiceMode").select_option("ai-male")
        go("study")
        expect(view.get_by_role("heading", name="Học tập", exact=True)).to_be_visible()
        go("home")
        nav.locator("[data-page='account']").click()
        page.locator("#auth .lm53-logout").click()
        expect(page.locator("#authForm")).to_be_visible()
        from server import db
        with db() as conn:
            conn.execute("UPDATE users SET role='admin' WHERE username=?", (username,))
        page.locator("#auser").fill(username)
        page.locator("#apass").fill(password)
        page.locator("#authForm button[type=submit]").click()
        expect(home).to_be_visible(timeout=15000)
        nav.locator("[data-page='account']").click()
        page.locator("#auth .lm53-control").click()
        admin_menu = page.locator("#lm51Menu")
        expect(admin_menu).to_be_visible(timeout=15000)
        for tab_id, heading, panel in [
            ("users", "Học viên", "#searchUsers"),
            ("knowledge", "Kho kiến thức", "#dailyGenerate"),
            ("audio", "Kho âm thanh", "#lmAudioAdmin"),
            ("ai", "Hệ thống AI", "#lv2Daily"),
            ("premium", "Premium & thông báo", "#lmPromoAdmin"),
            ("settings", "Chế độ hệ thống", "#kmModeAdmin"),
            ("overview", "Tổng quan", "#lmHubAdmin"),
        ]:
            tab_button = admin_menu.locator(f"[data-page='{tab_id}']")
            tab_button.click()
            expect(tab_button).to_have_attribute("aria-pressed", "true")
            expect(page.locator("#lm51Head h2")).to_have_text(heading)
            expect(page.locator("#admin " + panel)).to_be_visible(timeout=15000)
            if tab_id == "users":
                page.locator("#admin #searchUsers").fill(username)
                expect(page.locator("#admin #userRows tr")).to_have_count(1)
        expect(page.locator("#lmMaintenance")).to_be_visible(timeout=15000)
        page.locator("#lmMaintenance [data-scan]").click()
        expect(page.locator("#lmMaintenance .maint-status")).to_contain_text("Đã kiểm tra", timeout=30000)
        expect(page.locator("#lmMaintenance").get_by_text("Độ phủ 2 giọng theo TOPIK")).to_be_visible()
        expect(page.locator("#lmMaintenance").get_by_text("TOPIK 6 ·", exact=False)).to_be_visible()
        nav.locator("[data-page='study']").click()
        expect(view.get_by_role("heading", name="Học tập", exact=True)).to_be_visible()
        expect(page.locator("#admin")).not_to_be_visible()

    assert not errors, errors
    print(name + ": passed")
    context.close()
    browser.close()

def test_tablet(engine, options):
    browser=engine.launch()
    context=browser.new_context(ignore_https_errors=True, **options)
    page=context.new_page()
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto(BASE,wait_until="domcontentloaded")
    home=page.locator("#lm31Dashboard[data-premium-decorated='1']")
    expect(home).to_be_visible(timeout=15000)
    home.get_by_role("button",name="Kế hoạch ›",exact=True).click()
    expect(page.locator("#lm40Adaptive")).to_be_visible()
    page.locator("#lm40AdaptiveLevel").select_option("5")
    expect(page.locator("#lm40AdaptiveLevel")).to_have_value("5")
    page.get_by_role("button",name="Luyện theo điểm yếu").click()
    expect(page.locator("#view .lmv2-answer").first).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    assert not errors,errors
    context.close()
    browser.close()
    print("WebKit iPad: passed")

with sync_playwright() as p:
    test_browser(p.chromium, "Chromium desktop", {"viewport":{"width":1280,"height":800}})
    test_browser(p.webkit, "WebKit mobile", p.devices["iPhone 13"])
    test_tablet(p.webkit, p.devices["iPad (gen 7)"])
