"""Exercise the Pages artifact under its project path using real CDN assets."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from time import perf_counter

from playwright.sync_api import expect, sync_playwright


def seed_first_level(route):
    # Seed only the test response. The published app keeps its random levels.
    response = route.fetch()
    assert response.ok
    route.fulfill(
        response=response,
        body="import numpy as np\nnp.random.seed(0)\n" + response.text(),
    )


def play(page, url):
    sockets = []
    errors = []
    downloads = []
    page.on("websocket", lambda socket: sockets.append(socket.url))
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("requestfailed", lambda req: print(req.failure, req.url))
    page.context.on("requestfinished", lambda req: downloads.append(req))
    page.context.route(url + "app.py", seed_first_level, times=1)

    start = perf_counter()
    page.goto(url)
    chart = page.locator(".js-plotly-plot")
    predictions = chart.locator(".scatterlayer .trace").nth(1).locator(".point")
    expect(predictions).to_have_count(20, timeout=120_000)
    elapsed = perf_counter() - start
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

    # Check a fresh game on a small phone before any tap can auto-scroll the page.
    page.set_viewport_size({"width": 375, "height": 548})
    page.reload()
    # Simulate the missing rows seen with a content blocker on iOS.
    page.add_style_tag(
        content=".stHorizontalBlock, .stColumn { display: none !important }"
    )
    expect(predictions).to_have_count(20, timeout=120_000)
    expect(chart).to_be_visible()
    expect(level).to_be_visible()
    expect(score).to_be_visible()
    expect(level).to_have_text("1")
    expect(fields).to_have_count(2)
    for field in fields.all():
        expect(field).to_be_in_viewport(ratio=1)
    increment = page.get_by_role("button", name="Increment", exact=True).first
    expect(increment).to_be_in_viewport(ratio=1)
    increment.tap()
    expect(page.get_by_text("y = 0.100x_1+0.000")).to_be_visible()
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
