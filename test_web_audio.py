"""Optional integration test. Pass the path to a Chromium-compatible browser."""

import json
import sys
import wave
from pathlib import Path

from playwright.sync_api import sync_playwright


def test(executable):
    out = Path("output/web")
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=executable, headless=True)
        p = browser.new_page()
        errors = []
        p.on("pageerror", lambda error: errors.append(str(error)))
        p.goto(Path("HandMusic.html").resolve().as_uri())
        for width in (390, 1240):
            p.set_viewport_size({"width": width, "height": 915})
            p.screenshot(path=str(out / f"{width}.png"), full_page=True)
            assert p.evaluate("document.body.scrollWidth") == width
        assert p.locator("[data-step]").count() == 112
        p.click("#play")
        p.wait_for_selector(".lit", timeout=3000)
        p.click("#play")
        assert p.locator("#pitch").is_disabled()
        assert not p.locator("#tool option[value='+fork']").count()
        p.select_option("#tool", "@coxa")
        with p.expect_download() as result:
            p.click("#json")
        result.value.save_as(out / "corpo.json")
        body = json.loads((out / "corpo.json").read_text(encoding="utf-8"))
        assert body["body_only"] and body["tracks"][0]["bars"][0][0][1] == "@coxa"
        with p.expect_download() as result:
            p.click("#wav")
        result.value.save_as(out / "corpo.wav")
        with wave.open(str(out / "corpo.wav")) as wf:
            assert any(wf.readframes(wf.getnframes()))
        p.on("dialog", lambda d: d.accept())
        p.select_option("#mode", "loop")
        p.select_option("#tool", "+fork")
        p.select_option("#surface", "plastic_cup")
        p.click("#b")
        p.click("[data-step='17'] >> nth=0")
        for ext in ("json", "wav"):
            with p.expect_download() as item:
                p.click("#" + ext)
            item.value.save_as(out / ("take." + ext))
        with wave.open(str(out / "take.wav")) as f:
            assert f.getnchannels() == 2 and f.getframerate() == 44100
            assert f.getnframes() == round(44100 * 480 / 104)
            assert any(f.readframes(f.getnframes()))
        score = json.loads((out / "take.json").read_text(encoding="utf-8"))
        assert [0.25, "fork:plastic_cup", 0.63] in score["tracks"][0]["bars"][1]
        assert p.evaluate(
            "Object.keys(lib.clips).every(k=>getBuffer(ctx,k).duration>0)"
        )
        assert not errors, errors
        browser.close()
        print("Web Audio OK, 390 + 1240, body and legacy, four downloads")


if __name__ == "__main__":
    test(sys.argv[1])
