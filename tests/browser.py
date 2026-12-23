"""Exercise the Pages artifact under its project path using real CDN assets."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from time import perf_counter

from playwright.sync_api import expect, sync_playwright


def seed_levels(route):
    # Seed only the test response. The published app keeps its random levels.
    response = route.fetch()
    assert response.ok
    route.fulfill(
        response=response,
        body="import numpy as np\nnp.random.seed(0)\n" + response.text(),
    )


def check_phone(page, level):
    mobile = page.locator(".st-key-mobile")
    expect(mobile.get_by_text(f"Level {level}", exact=True)).to_be_in_viewport()
    expect(mobile.locator(".fit-score")).to_be_in_viewport(ratio=1)
    chart = mobile.get_by_test_id("stVegaLiteChart")
    expect(chart).to_be_in_viewport(ratio=1)
    expect(chart.locator('[aria-roledescription="square"]')).to_have_count(20)
    expect(chart.get_by_test_id("stElementToolbar")).not_to_be_visible()
    fields = page.get_by_role("spinbutton")
    expect(fields).to_have_count(level + 1)
    assert chart.bounding_box()["y"] < fields.first.bounding_box()["y"]
    for field in fields.all():
        expect(field).to_be_in_viewport(ratio=1)
    for button in page.locator(".stNumberInput button").all():
        expect(button).to_be_in_viewport(ratio=1)
        box = button.bounding_box()
        assert min(box["width"], box["height"]) >= 44, box


def play(page, url):
    sockets = []
    errors = []
    downloads = []
    page.on("websocket", lambda socket: sockets.append(socket.url))
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("requestfailed", lambda req: print(req.failure, req.url))
    page.context.on("requestfinished", lambda req: downloads.append(req))
    page.context.route(url + "app.py", seed_levels, times=1)

    start = perf_counter()
    page.goto(url)
    chart = page.get_by_test_id("stVegaLiteChart").filter(visible=True)
    predictions = chart.locator('[aria-roledescription="square"]')
    expect(predictions).to_have_count(20, timeout=120_000)
    elapsed = perf_counter() - start
    expect(chart.locator('[aria-roledescription="circle"]')).to_have_count(20)
    expect(chart.locator('[aria-roledescription="rule mark"]')).to_have_count(20)
    assert not any("plotly" in req.url.lower() for req in downloads)
    size = sum(req.sizes()["responseBodySize"] for req in downloads)
    print(f"First chart in {elapsed:.1f}s, {size / 1e6:.1f} MB of response bodies")

    level, score = page.get_by_test_id("stMetricValue").all()
    fields = page.get_by_role("spinbutton")
    expect(level).to_have_text("1")
    expect(fields).to_have_count(2)
    initial_score = score.inner_text()
    initial_point = predictions.first.get_attribute("transform")

    # With seed 0 the target is y ≈ 1.764x + 0.411.
    fields.nth(1).fill("0.411")
    fields.nth(1).press("Enter")
    expect(page.get_by_text("y = 0.000x_1+0.411")).to_be_visible()
    expect(score).not_to_have_text(initial_score)
    expect(predictions.first).not_to_have_attribute("transform", initial_point)
    next_level = page.get_by_role("button", name="Next Level", exact=False)
    expect(next_level).to_have_count(0)

    fields.first.fill("1.764")
    fields.first.press("Enter")
    expect(score).to_have_text("1.000")
    expect(page.get_by_role("dialog")).to_be_visible()
    next_level.click()
    expect(level).to_have_text("2")
    expect(fields).to_have_count(3)
    for field in fields.all():
        expect(field).to_have_value("0.000")
    expect(page.get_by_role("dialog")).to_have_count(0)

    # Rotate into the mobile layout and reproduce the iOS content filter.
    page.set_viewport_size({"width": 375, "height": 548})
    page.add_style_tag(
        content=".stHorizontalBlock, .stColumn { display: none !important }"
    )
    check_phone(page, 2)

    # The test response resets the seed before each new level.
    equation = page.locator(".fit-equation")
    for i, value in [(2, "0.411"), (1, "0.400"), (0, "1.764")]:
        fields.nth(i).fill(value)
        fields.nth(i).press("Enter")
        expect(equation).to_contain_text(value)
    next_level.tap()
    expect(page.get_by_role("dialog")).to_have_count(0)
    check_phone(page, 3)

    # Start with the unmodified app on a small phone.
    page.reload()
    expect(predictions).to_have_count(20, timeout=120_000)
    check_phone(page, 1)
    increment = page.get_by_role("button", name="Increment", exact=True).first
    increment.tap()
    expect(equation).to_have_text("y = 0.100x₁+0.000")
    # Autoranging can leave an extreme point fixed. A nonzero slope must
    # spread the previously flat predictions across multiple y positions.
    page.wait_for_function(
        """() => {
            const points = document.querySelectorAll(
                '.st-key-mobile [aria-roledescription="square"]'
            );
            return new Set([...points].map(p => p.getBoundingClientRect().y)).size > 1;
        }"""
    )
    help_text = page.get_by_text("Tap − or +", exact=False)
    expect(help_text).not_to_be_visible()
    page.get_by_text("How to play", exact=True).tap()
    expect(help_text).to_be_visible()
    expect(page.get_by_test_id("stException")).to_have_count(0)
    assert not sockets, sockets
    assert not errors, errors


if __name__ == "__main__":
    handler = partial(SimpleHTTPRequestHandler, directory="build")
    with (
        ThreadingHTTPServer(("127.0.0.1", 0), handler) as server,
        sync_playwright() as pw,
    ):
        Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch()
        play(
            browser.new_page(has_touch=True),
            f"http://127.0.0.1:{server.server_port}/manual_modelling_demo/",
        )
        browser.close()
