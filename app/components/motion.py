from __future__ import annotations

import streamlit as st

# The motion layer script. It runs inside a same-origin iframe (st.iframe
# documents JavaScript execution and same-origin access for HTML content)
# and progressively enhances the parent app's already-rendered DOM:
# count-up metric values, scroll-reveal, pointer tilt, and hero parallax.
# Every enhancement is defensive: if anything fails, the native Streamlit
# UI remains exactly as rendered. No text, value, element, or logic is
# created or altered semantically — displayed numbers always settle on the
# exact string Streamlit rendered.
_MOTION_HTML = r"""
<!DOCTYPE html>
<html><head><meta charset="utf-8"></head><body>
<script>
(function () {
  var W, D;
  try {
    W = window.parent;
    D = W.document;
  } catch (e) { return; }
  if (!W || !D || !D.body) { return; }

  /* The host iframe can be recreated on reruns; retire any observer a
     previous copy of this script installed before installing a new one. */
  if (W.__ovMotionObserver) {
    try { W.__ovMotionObserver.disconnect(); } catch (e) {}
  }

  var reduceMotion = false;
  try { reduceMotion = W.matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (e) {}
  var finePointer = false;
  try { finePointer = W.matchMedia("(pointer: fine)").matches; } catch (e) {}

  /* ---------------- Count-up for metric values ---------------- */
  var NUMERIC = /^(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?|\.\d+)\s*(%|ms)?$/;

  function formatNumber(value, decimals, useComma) {
    var fixed = value.toFixed(decimals);
    if (!useComma) { return fixed; }
    var parts = fixed.split(".");
    parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ",");
    return parts.join(".");
  }

  function animateCount(el, target, decimals, useComma, suffix, finalText) {
    var duration = 1150;
    var startTime = W.performance.now();
    el.dataset.ovCounting = "1";
    el.dataset.ovCountStart = String(Date.now());
    var timer = W.setInterval(function () {
      var t = Math.min((W.performance.now() - startTime) / duration, 1);
      var eased = 1 - Math.pow(1 - t, 3);
      if (t >= 1) {
        W.clearInterval(timer);
        delete el.dataset.ovCounting;
        el.textContent = finalText;
      } else {
        el.textContent = formatNumber(target * eased, decimals, useComma) + suffix;
      }
    }, 16);
  }

  function prepareCount(el) {
    var current = (el.textContent || "").trim();
    if (el.dataset.ovCounted) {
      /* Repair a value orphaned mid-animation by a retired script copy. */
      var counting = el.dataset.ovCounting === "1";
      var started = parseInt(el.dataset.ovCountStart || "0", 10);
      var orphaned = counting && started && (Date.now() - started > 2200);
      if ((!counting || orphaned) && el.dataset.ovFinal && current !== el.dataset.ovFinal) {
        el.textContent = el.dataset.ovFinal;
        delete el.dataset.ovCounting;
      }
      return;
    }
    var m = current.match(NUMERIC);
    if (!m) { return; }
    var target = parseFloat(m[1].replace(/,/g, ""));
    if (!isFinite(target) || target <= 0) { return; }
    el.dataset.ovCounted = "1";
    el.dataset.ovFinal = current;
    if (reduceMotion) { return; }
    var useComma = m[1].indexOf(",") >= 0;
    var decimals = (m[1].split(".")[1] || "").length;
    var suffix = m[2] ? (m[2] === "%" ? "%" : " ms") : "";
    animateCount(el, target, decimals, useComma, suffix, current);
  }

  /* ---------------- Scroll reveal ---------------- */
  var REVEAL_SELECTOR = '[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stMetric"], [data-testid="stImage"], [data-testid="stDataFrame"], [data-testid="stAlert"], [data-testid^="stKey-ov_sec_"]';
  var revealBatch = 0;
  var io = null;
  if (!reduceMotion && "IntersectionObserver" in W) {
    io = new W.IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          revealNow(entry.target);
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1, rootMargin: "0px 0px -6% 0px" });
  }

  function revealNow(el) {
    el.classList.add("ov-in");
    W.setTimeout(function () {
      el.classList.remove("ov-reveal", "ov-in");
      el.style.transitionDelay = "";
    }, 1150);
  }

  function prepareReveal(el) {
    if (el.dataset.ovReveal) { return; }
    el.dataset.ovReveal = "1";
    if (reduceMotion || !io) { return; }
    var rect = el.getBoundingClientRect();
    if (rect.top < W.innerHeight * 0.92) { return; }
    el.classList.add("ov-reveal");
    el.style.transitionDelay = ((revealBatch++ % 5) * 60) + "ms";
    io.observe(el);
    /* Safety: content must never stay hidden. */
    W.setTimeout(function () {
      if (el.classList.contains("ov-reveal") && !el.classList.contains("ov-in")) {
        revealNow(el);
      }
    }, 2600);
  }

  /* ---------------- Pointer tilt ---------------- */
  function attachTilt(el, maxDeg) {
    if (el.dataset.ovTilt) { return; }
    el.dataset.ovTilt = "1";
    el.classList.add("ov-tilt");
    el.addEventListener("pointermove", function (ev) {
      el.classList.remove("ov-reveal", "ov-in");
      el.style.transitionDelay = "";
      /* A completed entrance animation (fill: both) would otherwise
         override the inline tilt transform. It has already played. */
      el.style.animation = "none";
      var r = el.getBoundingClientRect();
      if (r.width === 0 || r.height === 0) { return; }
      var px = (ev.clientX - r.left) / r.width - 0.5;
      var py = (ev.clientY - r.top) / r.height - 0.5;
      el.style.transform = "perspective(700px) rotateX(" + (-py * maxDeg).toFixed(2) + "deg) rotateY(" + (px * maxDeg).toFixed(2) + "deg) translateY(-4px)";
    });
    el.addEventListener("pointerleave", function () {
      el.style.transform = "";
    });
  }

  /* ---------------- Hero mouse parallax ---------------- */
  function attachHero(hero) {
    if (hero.dataset.ovHero) { return; }
    hero.dataset.ovHero = "1";
    if (reduceMotion || !finePointer) { return; }
    hero.addEventListener("pointermove", function (ev) {
      var r = hero.getBoundingClientRect();
      if (r.width === 0 || r.height === 0) { return; }
      var px = (ev.clientX - r.left) / r.width - 0.5;
      var py = (ev.clientY - r.top) / r.height - 0.5;
      hero.style.setProperty("--ov-px", px.toFixed(3));
      hero.style.setProperty("--ov-py", py.toFixed(3));
    });
    hero.addEventListener("pointerleave", function () {
      hero.style.setProperty("--ov-px", "0");
      hero.style.setProperty("--ov-py", "0");
    });
  }

  /* ---------------- Scan orchestration ---------------- */
  function scan() {
    var i, list;
    list = D.querySelectorAll('[data-testid="stMetricValue"]');
    for (i = 0; i < list.length; i++) { prepareCount(list[i]); }
    list = D.querySelectorAll(REVEAL_SELECTOR);
    for (i = 0; i < list.length; i++) { prepareReveal(list[i]); }
    if (finePointer && !reduceMotion) {
      list = D.querySelectorAll('[data-testid="stKey-ov_class_gallery"] [data-testid="stImage"]');
      for (i = 0; i < list.length; i++) { attachTilt(list[i], 6); }
      if (/team/i.test(W.location.pathname)) {
        list = D.querySelectorAll('[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"]');
        for (i = 0; i < list.length; i++) { attachTilt(list[i], 4); }
      }
    }
    var hero = D.querySelector('[data-testid="stKey-ov_hero_media"]');
    if (hero) { attachHero(hero); }
  }

  var scanTimer = null;
  function scheduleScan() {
    if (scanTimer !== null) { return; }
    scanTimer = W.setTimeout(function () { scanTimer = null; scan(); }, 150);
  }

  var observer = new W.MutationObserver(scheduleScan);
  observer.observe(D.body, { childList: true, subtree: true });
  W.__ovMotionObserver = observer;

  scan();
  W.setTimeout(scan, 400);
  W.setTimeout(scan, 1200);
})();
</script>
</body></html>
"""


def inject_motion() -> None:
    """Inject the JS motion layer (count-up, scroll reveal, tilt, parallax).

    Renders a 1px same-origin iframe whose script enhances the parent app's
    DOM. The host container is collapsed to zero height by CSS
    (``stKey-ov_motion_host`` in :func:`inject_styles`). Presentation only.
    """
    with st.container(key="ov_motion_host"):
        st.iframe(_MOTION_HTML, height=1)
