/* =========================================================================
   Newforce — site.js
   Runs on every page. Each feature is a small function that does nothing
   if its markup is not on the page. Order:
     1. Setup (motion preference, smooth scroll, GSAP)
     2. Header (scrolled state, mega menus, mobile menu)
     3. Page theme (light/dark as sections scroll past)
     4. Reveals and headline splits
     5. Timeline and stepper
     6. Magnetic buttons, office clocks, copy buttons
     7. Enquiry form (same endpoint and fields as the current site)
   Libraries (self-hosted in /assets/vendor): GSAP 3 + ScrollTrigger +
   SplitText, Lenis. If any fail to load, the page still works: content is
   visible by default and only animated when the libraries are present.
   ========================================================================= */
(function () {
  "use strict";

  var root = document.documentElement;
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduced) root.classList.add("reduced");

  /* Product videos: still image + play button for people who asked for less motion;
     otherwise play only while on screen. */
  Array.prototype.forEach.call(document.querySelectorAll("video[autoplay]"), function (v) {
    if (reduced) {
      v.removeAttribute("autoplay"); v.pause(); v.controls = true;
      return;
    }
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
          else v.pause();
        });
      }, { threshold: 0.15 }).observe(v);
    }
  });

  var hasGsap = typeof window.gsap !== "undefined" && typeof window.ScrollTrigger !== "undefined";
  var motion = hasGsap && !reduced;
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  /* 1. Setup ------------------------------------------------------------- */
  var lenis = null;
  if (motion) {
    gsap.registerPlugin(ScrollTrigger);
    if (window.SplitText) gsap.registerPlugin(SplitText);
    if (window.Lenis) {
      lenis = new Lenis({ lerp: 0.1, wheelMultiplier: 1, smoothWheel: true });
      lenis.on("scroll", ScrollTrigger.update);
      gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
      gsap.ticker.lagSmoothing(0);
      // In-page anchor links go through Lenis so the smooth scroll is kept
      $$('a[href^="#"]').forEach(function (a) {
        a.addEventListener("click", function (e) {
          var id = a.getAttribute("href");
          if (id.length < 2) return;
          var target = document.querySelector(id);
          if (!target) return;
          e.preventDefault();
          if (a.classList.contains("skip-link")) { window.scrollTo(0, 0); target.focus({ preventScroll: true }); return; }
          lenis.scrollTo(target, { offset: -100 });
          history.replaceState(null, "", id);
        });
      });
    }
  }

  /* Logo fallback: if the logo image is missing, show the text wordmark */
  $$(".brand img, .f-brand img").forEach(function (img) {
    var fail = function () { img.closest(".brand, .f-brand").classList.add("no-logo"); };
    if (img.complete && img.naturalWidth === 0) fail();
    img.addEventListener("error", fail);
  });

  /* 2. Header ------------------------------------------------------------- */
  (function header() {
    var onScroll = function () { document.body.classList.toggle("is-scrolled", window.scrollY > 40); };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });

    // Mega menus: open on hover (desktop) and on click/keyboard (everyone)
    $$(".nav > li.has-mega").forEach(function (li) {
      var btn = $(".nav-link", li);
      var timer;
      var open = function () {
        clearTimeout(timer);
        $$(".nav > li.open").forEach(function (o) { if (o !== li) close(o); });
        li.classList.add("open"); btn.setAttribute("aria-expanded", "true");
      };
      var close = function (el) {
        el = el || li;
        el.classList.remove("open");
        $(".nav-link", el).setAttribute("aria-expanded", "false");
      };
      var hoverAt = 0;
      // A mouse click on a menu that hover has just opened keeps it open (people point, then click)
      btn.addEventListener("click", function (e) {
        var byMouse = e.detail > 0 && window.matchMedia("(hover: hover)").matches;
        if (li.classList.contains("open") && byMouse && hoverAt) { hoverAt = 0; return; }
        li.classList.contains("open") ? close() : open();
      });
      li.addEventListener("mouseenter", function () { if (window.matchMedia("(hover: hover)").matches) { if (!li.classList.contains("open")) hoverAt = Date.now(); open(); } });
      li.addEventListener("mouseleave", function () { timer = setTimeout(close, 140); });
      li.addEventListener("focusout", function (e) { if (!li.contains(e.relatedTarget)) close(); });
      li.addEventListener("keydown", function (e) { if (e.key === "Escape") { close(); btn.focus(); } });
    });
    // Escape closes any open menu, however it was opened (hover or click)
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Escape") return;
      $$(".nav > li.open").forEach(function (li) {
        li.classList.remove("open"); $(".nav-link", li).setAttribute("aria-expanded", "false");
      });
    });
    document.addEventListener("click", function (e) {
      if (!e.target.closest(".nav > li.has-mega")) $$(".nav > li.open").forEach(function (li) {
        li.classList.remove("open"); $(".nav-link", li).setAttribute("aria-expanded", "false");
      });
    });

    // Mobile menu
    var burger = $(".burger"), menu = $(".mobile-menu");
    if (burger && menu) {
      var setOpen = function (on) {
        burger.setAttribute("aria-expanded", on ? "true" : "false");
        burger.setAttribute("aria-label", on ? "Close menu" : "Open menu");
        menu.classList.toggle("open", on);
        menu.setAttribute("aria-hidden", on ? "false" : "true");
        if (on) menu.removeAttribute("inert"); else menu.setAttribute("inert", "");
        [document.getElementById("main"), $(".site-footer"), $(".topstrip")].forEach(function (el) { if (el) { if (on) el.setAttribute("inert", ""); else el.removeAttribute("inert"); } });
        document.body.classList.toggle("menu-open", on);
        if (lenis) on ? lenis.stop() : lenis.start();
      };
      burger.addEventListener("click", function () { setOpen(burger.getAttribute("aria-expanded") !== "true"); });
      document.addEventListener("keydown", function (e) { if (e.key === "Escape" && menu.classList.contains("open")) { setOpen(false); burger.focus(); } });
      $$("a", menu).forEach(function (a) { a.addEventListener("click", function () { setOpen(false); }); });

      // Services and Products open as their own panel; Back returns to the main list
      var stack = $(".mm-stack", menu);
      var goTo = function (key, focusEl) {
        if (!stack) return;
        stack.setAttribute("data-at", key);
        $$("[data-go]", menu).forEach(function (b) { b.setAttribute("aria-expanded", b.getAttribute("data-go") === key ? "true" : "false"); });
        if (focusEl) setTimeout(function () { focusEl.focus({ preventScroll: true }); }, 60);
      };
      $$("[data-go]", menu).forEach(function (b) {
        b.addEventListener("click", function () { var k = b.getAttribute("data-go"); goTo(k, $("#mm-" + k + " .mm-back", menu)); });
      });
      $$("[data-back]", menu).forEach(function (b) {
        b.addEventListener("click", function () { var from = stack.getAttribute("data-at"); goTo("root", $('[data-go="' + from + '"]', menu)); });
      });
      burger.addEventListener("click", function () { if (burger.getAttribute("aria-expanded") === "false") setTimeout(function () { goTo("root"); }, 600); });
      // mark the page you are on
      var here = location.pathname.replace(/\/index\.html$/, "/").replace(/\.html$/, "").replace(/\/$/, "") || "/";
      $$("a", menu).forEach(function (a) {
        var h = (a.getAttribute("href") || "").split("#")[0].replace(/\.html$/, "").replace(/^\.\//, "");
        if (!h || /^(https?:|tel:)/.test(h)) return;
        var hh = h.replace(/^(\.\.\/)+/, "/"); if (hh.charAt(0) !== "/") hh = "/" + hh;
        if (here === hh || (hh !== "/" && here.slice(-hh.length) === hh)) a.setAttribute("aria-current", "page");
      });
    }
  })();

  /* 3. Page theme ----------------------------------------------------------
     Scroll-linked, not timed. Each <section data-theme> says light or dark.
     While the top edge of a section whose theme differs from the one before
     it crosses a band in the middle of the screen, the page background
     blends between the two in step with the scroll (body --t, 0 light to
     1 dark). Outside that band nothing moves. Text, lines, buttons and the
     logo switch once, at the halfway point, via body[data-theme].          */
  (function theme() {
    var sections = $$("main section[data-theme]");
    if (!sections.length || reduced) return;
    var body = document.body;
    var val = function (s) { return s.getAttribute("data-theme") === "dark" ? 1 : 0; };
    // Boundaries: sections whose theme differs from the previous section
    var edges = [];
    for (var i = 1; i < sections.length; i++) {
      if (val(sections[i]) !== val(sections[i - 1])) edges.push({ el: sections[i], from: val(sections[i - 1]), to: val(sections[i]) });
    }
    var ease = function (p) { return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; };
    var lastT = -1, lastTheme = "";
    var update = function () {
      var vh = window.innerHeight;
      var ref = vh * 0.6;          // reading line, a little below the middle
      var band = vh * 0.45;        // scroll distance over which one blend happens
      var t = val(sections[0]);
      for (var k = 0; k < edges.length; k++) {
        var top = edges[k].el.getBoundingClientRect().top;
        var p = (ref - (top - band / 2)) / band;   // 0 before the band, 1 after it
        p = Math.min(p, window.scrollY / band);      // at the very top the page keeps the first section's theme (short heroes)
        if (p <= 0) break;                           // this and later edges are still below
        t = p >= 1 ? edges[k].to : edges[k].from + (edges[k].to - edges[k].from) * ease(p);
        if (p < 1) break;
      }
      t = t >= 0.5 ? 1 : 0;   // snap: the 280 ms CSS transition on --t does the blend, so the page never rests on mid-grey
      if (t !== lastT) { body.style.setProperty("--t", t); lastT = t; }
      var th = t >= 0.5 ? "dark" : "light";
      if (th !== lastTheme) { body.setAttribute("data-theme", th); lastTheme = th; }
    };
    var queued = false;
    var onScroll = function () {
      if (queued) return;
      queued = true;
      requestAnimationFrame(function () { queued = false; update(); });
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    window.addEventListener("load", update);
    update();
  })();

  if (!motion) {
    // Without animation, still mark timeline items and steps as complete
    $$(".tl-item:not(.is-now)").forEach(function (el) { el.classList.add("is-lit"); });
  }

  /* 4. Reveals and headline splits ----------------------------------------- */
  if (motion) {
    // Reveals play exactly once. A tween is built paused (its hidden start state applied at once) and a
    // ScrollTrigger only calls play(). A layout refresh (resize, zoom, scrollbar appearing) can then never
    // rewind it to hidden, and anything above or inside the screen is played whichever way it was reached.
    var pending = [];
    var revealOnce = function (el, tween, start) {
      var go = function () { if (!tween.isActive() && tween.progress() < 1) tween.play(); };
      pending.push({ el: el, go: go, tween: tween });
      if (el.closest(".hero")) { go(); return; }   // the hero plays on load, never tied to scrolling
      ScrollTrigger.create({ trigger: el, start: start, once: true, onEnter: go, onEnterBack: go, onLeave: go });
    };
    // Safety net: anything on screen or above it that is still waiting gets played
    var sweep = function () {
      var vh = window.innerHeight;
      pending = pending.filter(function (p) {
        if (p.tween.progress() >= 1) return false;
        if (p.el.getBoundingClientRect().top < vh) { p.go(); }
        return true;
      });
    };
    var sweepT;
    window.addEventListener("scroll", function () { clearTimeout(sweepT); sweepT = setTimeout(sweep, 180); }, { passive: true });
    window.addEventListener("resize", function () { clearTimeout(sweepT); sweepT = setTimeout(sweep, 250); });
    window.addEventListener("load", function () { setTimeout(sweep, 400); });
    window.addEventListener("pageshow", function () { setTimeout(sweep, 100); });

    // The hero (top of every page) animates with CSS, not GSAP: a CSS animation always ends visible,
    // even when the browser pauses scripts and animation frames (window covered or minimised while the
    // page loads, power saving, a background tab). A GSAP hidden start state could stay stuck there.
    var heroEls = [];

    // Headlines marked data-split rise in word by word
    $$("[data-split]").forEach(function (el) {
      if (!window.SplitText) return;
      var split = new SplitText(el, { type: "words", wordsClass: "word", aria: "auto" });
      if (el.closest(".hero")) {
        split.words.forEach(function (w, i) { w.style.setProperty("--i", i); });
        el.classList.add("hero-split"); heroEls.push(el);
        return;
      }
      revealOnce(el, gsap.from(split.words, {
        yPercent: 60, opacity: 0, duration: 0.6, ease: "expo.out", stagger: 0.025,
        paused: true, immediateRender: true
      }), "top 92%");
    });

    // Single elements fade up
    $$("[data-reveal]").forEach(function (el) {
      if (el.closest(".hero")) {
        el.style.setProperty("--d", Math.min(parseFloat(el.getAttribute("data-delay") || 0), 0.15) + "s");
        heroEls.push(el);
        return;
      }
      revealOnce(el, gsap.from(el, {
        y: 16, opacity: 0, duration: 0.6, ease: "expo.out",
        delay: Math.min(parseFloat(el.getAttribute("data-delay") || 0), 0.15), paused: true, immediateRender: true
      }), "top 88%");
    });
    // Belt and braces: whatever happened, the hero is fully shown 2.5 s after the page loads
    var heroDone = function () { root.classList.add("hero-done"); };
    setTimeout(heroDone, 1400);
    window.addEventListener("pageshow", function (e) { if (e.persisted) heroDone(); });

    // Groups: children fade up one after another
    $$("[data-stagger]").forEach(function (group) {
      var kids = group.children;
      if (!kids.length) return;
      // CSS transitions are paused while GSAP moves the cards, and GSAP's inline
      // styles are removed afterwards, so cards always end level and the CSS hover
      // lift still works.
      var list = Array.prototype.slice.call(kids);
      revealOnce(group, gsap.from(list, {
        y: 16, opacity: 0, duration: 0.5, ease: "expo.out", stagger: 0.05,
        paused: true, immediateRender: true, clearProps: "transform,opacity",
        onStart: function () { list.forEach(function (k) { k.classList.add("is-gsap"); }); },
        onComplete: function () { list.forEach(function (k) { k.classList.remove("is-gsap"); }); }
      }), "top 85%");
    });

    // Product screenshots start tilted back and settle flat as the page scrolls
    $$("[data-tilt]").forEach(function (el) {
      gsap.fromTo(el, { rotateX: 16, scale: 0.94, y: 30 }, {
        rotateX: 0, scale: 1, y: 0, ease: "none",
        scrollTrigger: { trigger: el, start: "top 95%", end: "top 25%", scrub: 0.6 }
      });
    });

    // Floating elements (e.g. the phone screenshot) drift upward with the scroll
    $$("[data-parallax]").forEach(function (el) {
      gsap.fromTo(el, { y: 70 }, { y: -30, ease: "none", scrollTrigger: { trigger: el, start: "top bottom", end: "bottom top", scrub: 0.6 } });
    });

    // Hero gradient follows the scroll a little (parallax)
    $$(".hero-card .aurora").forEach(function (a) {
      gsap.to(a, { yPercent: 12, ease: "none", scrollTrigger: { trigger: a.closest(".hero-card"), start: "top top", end: "bottom top", scrub: true } });
    });
  }

  /* 4a. Dropdowns: select[data-dd] gets a searchable list in the site's style ---
     The native <select> stays in the page as the source of truth (form data, draft
     restore and the no-JS fallback); the custom list only sets selectedIndex and fires
     "change". Keyboard: arrows, Home/End, Enter, Escape, and typing filters the list. */
  var ddUid = 0;
  $$("select[data-dd]").forEach(function (sel) {
    var host = sel.parentNode;
    host.classList.add("dd-host");
    var id = "dd" + (++ddUid);
    var btn = document.createElement("button");
    btn.type = "button"; btn.className = "dd-trigger";
    btn.setAttribute("aria-haspopup", "listbox"); btn.setAttribute("aria-expanded", "false");
    btn.setAttribute("aria-controls", id + "-pop");
    btn.setAttribute("aria-label", (sel.getAttribute("aria-label") || "Choose") + ": " + sel.options[sel.selectedIndex].text);
    host.appendChild(btn);
    sel.tabIndex = -1; sel.setAttribute("aria-hidden", "true");

    var pop = document.createElement("div");
    pop.className = "dd-pop"; pop.id = id + "-pop"; pop.hidden = true;
    var search = document.createElement("input");
    search.type = "text"; search.className = "dd-search"; search.autocomplete = "off"; search.spellcheck = false;
    search.placeholder = sel.getAttribute("data-dd-search") || "Search";
    search.setAttribute("role", "combobox"); search.setAttribute("aria-expanded", "true");
    search.setAttribute("aria-controls", id + "-list"); search.setAttribute("aria-autocomplete", "list");
    search.setAttribute("aria-label", search.placeholder);
    var list = document.createElement("ul");
    list.className = "dd-list"; list.id = id + "-list"; list.setAttribute("role", "listbox");
    list.setAttribute("data-lenis-prevent", "");   // let the wheel and touch scroll the list, not the page
    var empty = document.createElement("p"); empty.className = "dd-empty"; empty.textContent = "No matches"; empty.hidden = true;
    pop.appendChild(search); pop.appendChild(list); pop.appendChild(empty);
    (sel.closest(".fx-field") || host).appendChild(pop);

    // Build rows from the <select>: group titles, then options ("Name (+44)" → name and code)
    var rows = [];
    Array.prototype.forEach.call(sel.children, function (node, gi) {
      var opts = node.tagName === "OPTGROUP" ? node.children : [node];
      var head = null;
      if (node.tagName === "OPTGROUP") {
        head = document.createElement("li"); head.className = "dd-group"; head.setAttribute("role", "presentation");
        head.textContent = node.label; list.appendChild(head);
      }
      Array.prototype.forEach.call(opts, function (o) {
        var idx = Array.prototype.indexOf.call(sel.options, o);
        var m = o.text.match(/^(.*?)\s*\((\+[\d ]+)\)$/);
        var li = document.createElement("li");
        li.className = "dd-opt"; li.id = id + "-o" + idx; li.setAttribute("role", "option");
        li.innerHTML = '<span class="dd-name"></span><span class="dd-code"></span>';
        li.firstChild.textContent = m ? m[1] : o.text;
        li.lastChild.textContent = m ? m[2] : "";
        list.appendChild(li);
        var iso = o.getAttribute("data-iso") || "";
        rows.push({ li: li, idx: idx, head: head, group: gi, iso: iso,
                    key: (o.text + " " + iso + (iso === "GB" ? " uk great britain england" : "") + (iso === "US" ? " usa america" : "") + (iso === "AE" ? " uae" : "")).toLowerCase() });
      });
    });
    var visible = rows.slice(), active = -1;
    var order = Array.prototype.slice.call(list.children);                 // original order, restored when the search is cleared
    var pri = {}; rows.forEach(function (r) { if (r.group === 0 && sel.children[0].tagName === "OPTGROUP" && r.iso) pri[r.iso] = 1; });

    var setActive = function (i, scroll) {
      if (active > -1 && visible[active]) visible[active].li.classList.remove("is-active");
      active = Math.max(0, Math.min(i, visible.length - 1));
      var r = visible[active]; if (!r) { search.removeAttribute("aria-activedescendant"); return; }
      r.li.classList.add("is-active"); search.setAttribute("aria-activedescendant", r.li.id);
      if (scroll) r.li.scrollIntoView({ block: "nearest" });
    };
    var filter = function () {
      var q = search.value.trim().toLowerCase().replace(/^00/, "+");
      var searching = q.length > 0, seen = {};
      visible = [];
      rows.forEach(function (r) {
        // While searching, the "Where we work" shortcuts are hidden so no country appears twice
        var ok = searching ? (r.group > 0 || rows.length === 0) && r.key.indexOf(q) > -1 && !seen[r.idx] : true;
        if (searching && r.group === 0) ok = false;
        r.li.hidden = !ok; if (ok) { visible.push(r); seen[r.idx] = 1; }
      });
      $$(".dd-group", list).forEach(function (g) { g.hidden = searching; });
      // Rank matches: exact code, then name starts with the query, then anywhere; ties go to our countries first
      if (searching) {
        var rank = function (r) {
          var code = r.li.lastChild.textContent.replace(/\s/g, ""), name = r.li.firstChild.textContent.toLowerCase();
          var q2 = q.replace(/\s/g, ""), qn = q2.replace(/^\+/, "");
          var ALIAS = { uk: "GB", gb: "GB", us: "US", usa: "US", uae: "AE", nl: "NL", in: "IN" };
          var score = (code === q2 || code === "+" + qn || ALIAS[q] === r.iso) ? 0 : name.indexOf(q) === 0 ? 1 : (code.indexOf(q2) === 0 || code.indexOf("+" + qn) === 0) ? 2 : 3;
          return score * 2 + (pri[r.iso] ? 0 : 1);
        };
        visible.sort(function (x, y) { return rank(x) - rank(y) || x.key.localeCompare(y.key); });
        visible.forEach(function (r) { list.appendChild(r.li); });
      } else {
        order.forEach(function (n) { list.appendChild(n); });
      }
      empty.hidden = visible.length > 0;
      setActive(0, true);
    };
    var mark = function () {
      rows.forEach(function (r) { var on = r.idx === sel.selectedIndex; r.li.setAttribute("aria-selected", on ? "true" : "false"); });
      btn.setAttribute("aria-label", (sel.getAttribute("aria-label") || "Choose") + ": " + sel.options[sel.selectedIndex].text);
    };
    var open = function () {
      if (!pop.hidden) return;
      mark(); pop.hidden = false; btn.setAttribute("aria-expanded", "true"); host.classList.add("is-open");
      search.value = ""; filter();
      // start on the current choice (first match in the list)
      for (var i = 0; i < visible.length; i++) if (visible[i].idx === sel.selectedIndex) { setActive(i, false); break; }
      var r = visible[active]; if (r) list.scrollTop = r.li.offsetTop - list.clientHeight / 2;
      search.focus({ preventScroll: true });
      document.addEventListener("pointerdown", outside, true);
    };
    var close = function (refocus) {
      if (pop.hidden) return;
      pop.hidden = true; btn.setAttribute("aria-expanded", "false"); host.classList.remove("is-open");
      document.removeEventListener("pointerdown", outside, true);
      if (refocus) btn.focus({ preventScroll: true });
    };
    var choose = function (r) {
      if (!r) return;
      sel.selectedIndex = r.idx; mark(); close(false);
      sel.dispatchEvent(new Event("change", { bubbles: true }));
    };
    var outside = function (e) { if (!pop.contains(e.target) && !host.contains(e.target)) close(false); };

    btn.addEventListener("click", function () { pop.hidden ? open() : close(true); });
    btn.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown" || e.key === "ArrowUp" || e.key === "Enter" || e.key === " ") { e.preventDefault(); open(); }
      else if (e.key.length === 1 && /\S/.test(e.key)) { open(); search.value = e.key; filter(); e.preventDefault(); }
    });
    search.addEventListener("input", filter);
    search.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown") { e.preventDefault(); setActive(active + 1, true); }
      else if (e.key === "ArrowUp") { e.preventDefault(); setActive(active - 1, true); }
      else if (e.key === "Home" && !search.value) { e.preventDefault(); setActive(0, true); }
      else if (e.key === "End" && !search.value) { e.preventDefault(); setActive(visible.length - 1, true); }
      else if (e.key === "Enter") { e.preventDefault(); choose(visible[active]); }
      else if (e.key === "Escape") { e.preventDefault(); close(true); }
      else if (e.key === "Tab") { close(false); }
    });
    list.addEventListener("click", function (e) {
      var li = e.target.closest(".dd-opt"); if (!li) return;
      for (var i = 0; i < rows.length; i++) if (rows[i].li === li) { choose(rows[i]); break; }
    });
    list.addEventListener("mousemove", function (e) {
      var li = e.target.closest(".dd-opt"); if (!li || li.classList.contains("is-active")) return;
      for (var i = 0; i < visible.length; i++) if (visible[i].li === li) { setActive(i, false); break; }
    });
    sel.addEventListener("change", mark);
  });

  /* 4c. Feature visuals on product pages: each plays its story step by step with a caption.
     [data-at] appears at its step, [data-st] turns from pending to done, [data-prog] fills to the
     value given for the step. Plays once when scrolled into view; dots jump to a step; Replay restarts. */
  (function featureStories() {
    var vis = $$("[data-vz]");
    if (!vis.length) return;
    var STEP = 1500;                                    // time each caption stays up
    vis.forEach(function (v) {
      var n = parseInt(v.getAttribute("data-stages"), 10) || 1, stage = 0, timer = null;
      var says = $$("[data-say]", v), dots = $$("[data-go]", v), cur = $(".vz-cur", v), replay = $(".vz-replay", v);
      var set = function (k) {
        stage = k;
        $$("[data-at],[data-st]", v).forEach(function (el) {
          var at = parseInt(el.getAttribute("data-at") || el.getAttribute("data-st"), 10);
          el.classList.toggle("on", at <= k);
        });
        $$("[data-st]", v).forEach(function (el) { el.classList.toggle("cur-step", parseInt(el.getAttribute("data-st"), 10) === k); });
        $$("[data-prog]", v).forEach(function (el) {
          var map = JSON.parse(el.getAttribute("data-prog")), val = 0;
          Object.keys(map).forEach(function (s) { if (parseInt(s, 10) <= k) val = map[s]; });
          el.style.setProperty("--p", val + "%");
        });
        says.forEach(function (li) { li.classList.toggle("cur", parseInt(li.getAttribute("data-say"), 10) === k); });
        dots.forEach(function (d) { var g = parseInt(d.getAttribute("data-go"), 10); d.classList.toggle("cur", g === k); d.classList.toggle("done", g < k); });
        if (cur) cur.textContent = Math.max(1, k);
        if (k >= 1 && $("[data-fly]", v)) v.classList.add("flying");
      };
      var stop = function () { clearInterval(timer); timer = null; };
      var play = function () {
        stop(); v.classList.remove("flying"); void v.offsetWidth; set(1);
        timer = setInterval(function () { if (stage >= n) { stop(); return; } set(stage + 1); }, STEP);
      };
      dots.forEach(function (d) { d.addEventListener("click", function () { stop(); set(parseInt(d.getAttribute("data-go"), 10)); }); });
      if (replay) replay.addEventListener("click", function () { set(0); setTimeout(play, 250); });
      if (reduced || !("IntersectionObserver" in window)) { set(n); v.classList.add("is-in"); return; }
      v.classList.add("vz-armed"); set(0);
      var io = new IntersectionObserver(function (es) {
        if (es[0].isIntersecting) { io.disconnect(); v.classList.add("is-in"); setTimeout(play, 120); }
      }, { threshold: 0.35 });
      io.observe(v);
    });
  })();

  /* 4g. Route arc ([data-mx-route]): a plane flies India → destination as the steps advance */
  (function motionRoute() {
    $$("[data-mx-route]").forEach(function (r) {
      var v = r.closest("[data-mx]"), svg = $(".mx-arc", r), base = $(".base", svg), lit = $(".lit", svg), plane = $(".mx-plane", r), tag = $(".mx-plane-tag", r);
      var P = JSON.parse(v.getAttribute("data-route-p") || "[0,1]"), L = JSON.parse(v.getAttribute("data-route-lab") || "[]");
      var cur = P[0], raf = null;
      var place = function (p) {
        var len = base.getTotalLength(); if (!len) return;
        var a = base.getPointAtLength(len * p), b = base.getPointAtLength(Math.min(len, len * p + 1)), c = base.getPointAtLength(Math.max(0, len * p - 1));
        var ang = Math.atan2(b.y - c.y, b.x - c.x) * 180 / Math.PI;
        plane.style.transform = "translate(" + a.x + "px," + a.y + "px)";
        plane.style.setProperty("--ang", ang + "deg");
        lit.style.strokeDashoffset = 100 - p * 100;
      };
      var draw = function () {
        var rb = r.getBoundingClientRect(), f = $$(".mx-flw", r).map(function (e) { return e.getBoundingClientRect(); });
        var x1 = f[0].right - rb.left + 10, y1 = f[0].top - rb.top + f[0].height / 2, x2 = f[1].left - rb.left - 10, y2 = f[1].top - rb.top + f[1].height / 2;
        var h = Math.min((x2 - x1) * 0.3, (y1 - 46) / 1.0);   // leaves room for the tag above the plane
        var d = "M" + x1 + "," + y1 + " C" + (x1 + (x2 - x1) * 0.22) + "," + (y1 - h * 1.3) + " " + (x2 - (x2 - x1) * 0.22) + "," + (y2 - h * 1.3) + " " + x2 + "," + y2;
        base.setAttribute("d", d); lit.setAttribute("d", d); place(cur);
      };
      var go = function (to, ms) {
        cancelAnimationFrame(raf);
        if (!ms) { cur = to; place(cur); return; }
        var from = cur, t0 = null;
        var tick = function (t) { if (t0 === null) t0 = t; var k = Math.min(1, (t - t0) / ms), e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
          cur = from + (to - from) * e; place(cur); if (k < 1) raf = requestAnimationFrame(tick); };
        raf = requestAnimationFrame(tick);
      };
      v.addEventListener("mx:step", function (e) {
        var k = Math.min(e.detail.k, P.length - 1);
        go(P[k], e.detail.animate ? 900 : 0);
        tag.textContent = L[k] || ""; tag.classList.toggle("is-on", !!L[k]);
      });
      draw(); place(cur);
      if ("ResizeObserver" in window) new ResizeObserver(draw).observe(r);
      window.addEventListener("load", draw);
    });
  })();

  /* 4d. Motion visuals v2 ([data-mx]): one timeline per visual, plays once in view */
  (function motionStories() {
    var vis = $$("[data-mx]");
    if (!vis.length) return;
    var fmt = function (n) { return Math.round(n).toLocaleString("en-GB"); };
    var count = function (el, ms) {
      var to = parseFloat(el.getAttribute("data-mx-count")), pre = el.getAttribute("data-prefix") || "", suf = el.getAttribute("data-suffix") || "", t0 = null;
      var tick = function (t) { if (t0 === null) t0 = t; var k = Math.min(1, (t - t0) / ms), e = 1 - Math.pow(2, -10 * k);
        el.textContent = pre + fmt(to * (k === 1 ? 1 : e)) + suf; if (k < 1) requestAnimationFrame(tick); };
      requestAnimationFrame(tick);
    };
    vis.forEach(function (v) {
      var n = parseInt(v.getAttribute("data-steps"), 10) || 1, gap = parseInt(v.getAttribute("data-gap"), 10) || 750, t0 = parseInt(v.getAttribute("data-t0"), 10) || 300;
      var fill = $(".mx-fill", v), nn = parseInt(v.getAttribute("data-nodes"), 10) || n, endCur = v.hasAttribute("data-end-cur");
      var set = function (k, animate) {
        if (fill) fill.style.setProperty("--p", nn > 1 ? Math.max(0, Math.min(1, (k - 1) / (nn - 1))) : 1);
        $$("[data-mx-node]", v).forEach(function (el) { var i = parseInt(el.getAttribute("data-mx-node"), 10);
          el.classList.toggle("is-done", i < k || (!endCur && k >= n && i === n)); el.classList.toggle("is-cur", i === k && (k < n || endCur)); });
        v.dispatchEvent(new CustomEvent("mx:step", { detail: { k: k, animate: animate } }));
        $$("[data-mx-row]", v).forEach(function (el) { var i = parseInt(el.getAttribute("data-mx-row"), 10), was = el.classList.contains("is-in");
          el.classList.toggle("is-in", i <= k); el.classList.toggle("is-new", i === k);
          if (animate && i === k && !was) $$("[data-mx-count]", el).forEach(function (c) { count(c, 900); }); });
        $$("[data-mx-at]", v).forEach(function (el) { el.classList.toggle("is-in", parseInt(el.getAttribute("data-mx-at"), 10) <= k); });
        $$("[data-mx-row-at]", v).forEach(function (el) { el.classList.toggle("is-new", parseInt(el.getAttribute("data-mx-row-at"), 10) === k && k < n); });
        if (animate && k === 1) $$("[data-mx-count]", v).forEach(function (c) { if (!c.closest("[data-mx-row]")) count(c, 1000); });
        $$("[data-mx-num]", v).forEach(function (el) { el.textContent = $$("[data-mx-at][data-done]", v).filter(function (x) { return parseInt(x.getAttribute("data-mx-at"), 10) <= k; }).length; });
        v.classList.toggle("is-done", k >= n);
      };
      // legend filters (hover, keyboard focus or tap a status to pick out its items)
      var fl = $$("[data-filter]", v), canHover = window.matchMedia("(hover: hover)").matches;
      var pick = function (f) { if (f) v.setAttribute("data-filter", f); else v.removeAttribute("data-filter");
        fl.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-filter") === f)); }); };
      fl.forEach(function (b) { var f = b.getAttribute("data-filter");
        b.setAttribute("aria-pressed", "false");
        b.addEventListener("click", function () { pick(v.getAttribute("data-filter") === f && !canHover ? null : f); });
        b.addEventListener("focus", function () { if (b.matches(":focus-visible")) pick(f); });
        if (canHover) { b.addEventListener("mouseenter", function () { pick(f); }); b.addEventListener("mouseleave", function () { pick(null); }); }
        b.addEventListener("blur", function () { pick(null); }); });
      if (reduced || !("IntersectionObserver" in window)) { set(n, false); return; }
      set(0, false);
      var io = new IntersectionObserver(function (es) {
        if (!es[0].isIntersecting) return; io.disconnect();
        for (var k = 1; k <= n; k++) (function (k) { setTimeout(function () { set(k, true); }, t0 + (k - 1) * gap); })(k);
      }, { threshold: 0.4 });
      io.observe(v);
    });
  })();

  /* 4e. Hub visual ([data-mx-hub]): systems wire up to SEL one by one, then data keeps flowing.
     Hover, focus or tap a system to see what moves through its connection. */
  (function motionHub() {
    $$("[data-mx-hub]").forEach(function (v) {
      var net = $(".mx-net", v), svg = $(".mx-wires", v), core = $(".mx-core", v), tiles = $$(".mx-sys", v);
      var gap = parseInt(v.getAttribute("data-gap"), 10) || 520, t0 = parseInt(v.getAttribute("data-t0"), 10) || 400;
      var NS = "http://www.w3.org/2000/svg", wires = [];
      svg.innerHTML = '<defs><linearGradient id="mx-wg" x1="0" x2="1"><stop offset="0" stop-color="#f28a1a" stop-opacity=".25"/><stop offset=".5" stop-color="#f28a1a" stop-opacity=".9"/><stop offset="1" stop-color="#f28a1a" stop-opacity=".25"/></linearGradient></defs>';
      tiles.forEach(function (t, i) {
        var g = document.createElementNS(NS, "g"); g.setAttribute("class", "mx-w"); g.setAttribute("data-w", i + 1);
        ["base", "lit", "pk in", "pk out"].forEach(function (c) { var p = document.createElementNS(NS, "path"); p.setAttribute("class", c); p.setAttribute("pathLength", "100"); g.appendChild(p); });
        g.style.setProperty("--d", (i * 0.6).toFixed(2)); svg.appendChild(g); wires.push(g);
      });
      var draw = function () {
        var nb = net.getBoundingClientRect(), cb = core.getBoundingClientRect();
        tiles.forEach(function (t, i) {
          var r = t.getBoundingClientRect(), left = r.left + r.width / 2 < cb.left + cb.width / 2;
          var x1 = (left ? r.right : r.left) - nb.left, y1 = r.top + r.height / 2 - nb.top;
          var x2 = (left ? cb.left : cb.right) - nb.left, y2 = cb.top + cb.height / 2 - nb.top + (i % 2 ? 1 : -1) * cb.height * 0.18;
          var dx = (x2 - x1) * 0.55;
          var d = "M" + x1 + "," + y1 + " C" + (x1 + dx) + "," + y1 + " " + (x2 - dx) + "," + y2 + " " + x2 + "," + y2;
          $$("path", wires[i]).forEach(function (p) { p.setAttribute("d", d); });
        });
      };
      draw();
      if ("ResizeObserver" in window) new ResizeObserver(draw).observe(net);
      window.addEventListener("load", draw);
      var cnt = $(".mx-cnt", v);
      var on = function (k) {
        core.classList.add("is-in");
        tiles.forEach(function (t, i) { t.classList.toggle("is-in", true); t.classList.toggle("is-on", i < k); wires[i].classList.toggle("is-on", i < k); });
        if (cnt) cnt.textContent = k;
        v.classList.toggle("is-done", k >= tiles.length);
      };
      // interaction
      var act = function (k) {
        if (!k) v.removeAttribute("data-act"); else v.setAttribute("data-act", k);
        tiles.forEach(function (t, i) { t.setAttribute("aria-pressed", String(i + 1 === k)); });
        wires.forEach(function (w, i) { w.classList.toggle("is-act", i + 1 === k); });
        $$("[data-info]", v).forEach(function (p) { p.classList.toggle("is-on", parseInt(p.getAttribute("data-info"), 10) === (k || 0)); });
      };
      var hover = window.matchMedia("(hover: hover)").matches;
      tiles.forEach(function (t, i) {
        t.addEventListener("click", function () { act(t.getAttribute("aria-pressed") === "true" && !hover ? 0 : i + 1); });
        t.addEventListener("focus", function () { if (t.matches(":focus-visible")) act(i + 1); });   // keyboard only; taps are handled by click
        if (hover) t.addEventListener("mouseenter", function () { act(i + 1); });
      });
      if (hover) $(".mx-net", v).addEventListener("mouseleave", function () { act(0); });
      v.addEventListener("focusout", function (e) { if (!v.contains(e.relatedTarget)) act(0); });
      if (reduced || !("IntersectionObserver" in window)) { on(tiles.length); return; }
      tiles.forEach(function (t) { t.classList.remove("is-in"); });
      var io = new IntersectionObserver(function (es) {
        if (!es[0].isIntersecting) return; io.disconnect(); draw();
        setTimeout(function () { core.classList.add("is-in"); }, 100);
        tiles.forEach(function (t, i) { setTimeout(function () { t.classList.add("is-in"); }, 250 + i * 90); });
        for (var k = 1; k <= tiles.length; k++) (function (k) { setTimeout(function () { on(k); }, t0 + k * gap); })(k);
      }, { threshold: 0.4 });
      io.observe(v);
    });
  })();

  /* 4f. Relation diagram ([data-mx-rel]): nodes, labelled wires drawn on a timeline, role info on hover/tap */
  (function motionRel() {
    $$("[data-mx-rel]").forEach(function (v) {
      var net = $(".mx-net", v), svg = $(".mx-wires", v), NS = "http://www.w3.org/2000/svg";
      var spec = JSON.parse(v.getAttribute("data-wires") || "[]"), n = parseInt(v.getAttribute("data-steps"), 10) || 1;
      var gap = parseInt(v.getAttribute("data-gap"), 10) || 600, t0 = parseInt(v.getAttribute("data-t0"), 10) || 300;
      var node = function (id) { return $('[data-node="' + id + '"]', v); };
      var W = spec.map(function (w, i) {
        var g = document.createElementNS(NS, "g"); g.setAttribute("class", "mx-w " + w.c);
        ["base", "lit", "pk in", "pk out"].forEach(function (c) { var p = document.createElementNS(NS, "path"); p.setAttribute("class", c); p.setAttribute("pathLength", "100"); g.appendChild(p); });
        g.style.setProperty("--d", (i * 0.7).toFixed(2)); svg.appendChild(g);
        var lab = document.createElement("span"); lab.className = "mx-lab " + w.c; lab.textContent = w.lab; lab.setAttribute("aria-hidden", "true"); net.appendChild(lab);
        return { s: w, g: g, lab: lab };
      });
      var pt = function (r, a, nb) {
        var x = r.left - nb.left, y = r.top - nb.top;
        if (a === "top") return [x + r.width / 2, y, 0, -1];
        if (a === "top-l") return [x + r.width * 0.26, y, 0, -1];
        if (a === "top-r") return [x + r.width * 0.74, y, 0, -1];
        if (a === "bottom") return [x + r.width / 2, y + r.height, 0, 1];
        if (a === "left") return [x, y + r.height / 2, -1, 0];
        return [x + r.width, y + r.height / 2, 1, 0];
      };
      var draw = function () {
        var nb = net.getBoundingClientRect();
        W.forEach(function (w) {
          var nar = net.clientWidth < 470, fa = nar && w.s.fa_n ? w.s.fa_n : w.s.fa, ta = nar && w.s.ta_n ? w.s.ta_n : w.s.ta;
          var a = pt(node(w.s.f).getBoundingClientRect(), fa, nb), b = pt(node(w.s.t).getBoundingClientRect(), ta, nb);
          var dist = Math.hypot(b[0] - a[0], b[1] - a[1]), k = Math.max(dist < 80 ? 8 : 28, dist * (fa === ta ? 0.32 : 0.45));
          if (fa === "top" && ta === "top") k = Math.min(k, (Math.min(a[1], b[1]) - 12) / 0.75);   // keep the arc inside the diagram
          if (a[3] && b[3] && a[3] !== b[3]) k = Math.min(k, Math.abs(b[1] - a[1]) * 0.55);   // vertical S-curves stay inside the gap
          var c1 = [a[0] + a[2] * k, a[1] + a[3] * k], c2 = [b[0] + b[2] * k, b[1] + b[3] * k];
          var d = "M" + a[0] + "," + a[1] + " C" + c1[0] + "," + c1[1] + " " + c2[0] + "," + c2[1] + " " + b[0] + "," + b[1];
          $$("path", w.g).forEach(function (p) { p.setAttribute("d", d); });
          w.lab.style.left = ((a[0] + 3 * c1[0] + 3 * c2[0] + b[0]) / 8) + "px";
          w.lab.style.top = ((a[1] + 3 * c1[1] + 3 * c2[1] + b[1]) / 8) + "px";
        });
      };
      draw();
      if ("ResizeObserver" in window) new ResizeObserver(draw).observe(net);
      window.addEventListener("load", draw);
      var set = function (k) {
        $$("[data-mx-at]", v).forEach(function (el) { el.classList.toggle("is-in", parseInt(el.getAttribute("data-mx-at"), 10) <= k); });
        W.forEach(function (w) { var on = w.s.at <= k; w.g.classList.toggle("is-on", on); w.lab.classList.toggle("is-on", on); });
        $$("[data-mx-count]", v).forEach(function (el) {
          var at = parseInt(el.getAttribute("data-count-at") || "1", 10), to = parseFloat(el.getAttribute("data-mx-count")), pre = el.getAttribute("data-prefix") || "";
          if (k < at) { el.textContent = pre + "0"; return; }
          if (k === at && !reduced) { var t0 = null; var tick = function (t) { if (t0 === null) t0 = t; var q = Math.min(1, (t - t0) / 1000), e = 1 - Math.pow(2, -10 * q);
            el.textContent = pre + Math.round(q === 1 ? to : to * e).toLocaleString("en-GB"); if (q < 1) requestAnimationFrame(tick); }; requestAnimationFrame(tick); }
        });
        v.classList.toggle("is-done", k >= n);
        if (k >= 1) draw();
      };
      var hover = window.matchMedia("(hover: hover)").matches;
      var act = function (id) {
        if (id) v.setAttribute("data-act", id); else v.removeAttribute("data-act");
        $$("[data-node]", v).forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-node") === id)); });
        W.forEach(function (w) { var hit = !!id && (w.s.f === id || w.s.t === id); w.g.classList.toggle("is-act", hit); w.lab.classList.toggle("is-act", hit); });
        $$("[data-info]", v).forEach(function (p) { p.classList.toggle("is-on", p.getAttribute("data-info") === (id || "0")); });
      };
      $$("[data-node]", v).forEach(function (b) { var id = b.getAttribute("data-node");
        b.addEventListener("click", function () { act(v.getAttribute("data-act") === id && !hover ? null : id); });
        b.addEventListener("focus", function () { if (b.matches(":focus-visible")) act(id); });
        if (hover) b.addEventListener("mouseenter", function () { act(id); });
      });
      if (hover) net.addEventListener("mouseleave", function () { act(null); });
      v.addEventListener("focusout", function (e) { if (!v.contains(e.relatedTarget)) act(null); });
      if (reduced || !("IntersectionObserver" in window)) { set(n); return; }
      set(0);
      var io = new IntersectionObserver(function (es) {
        if (!es[0].isIntersecting) return; io.disconnect();
        for (var k = 1; k <= n; k++) (function (k) { setTimeout(function () { set(k); }, t0 + (k - 1) * gap); })(k);
      }, { threshold: 0.4 });
      io.observe(v);
    });
  })();

  /* 4b. Legal pages: "On this page" list follows the section being read ---- */
  (function legalToc() {
    var toc = $("[data-toc]");
    if (!toc) return;
    var links = $$("a", toc), secs = links.map(function (a) { return document.getElementById(a.getAttribute("href").slice(1)); });
    var mq = window.matchMedia("(max-width: 960px)");
    if (mq.matches) toc.removeAttribute("open");            // collapsed on phones and tablets
    // On desktop the list is always open: the "On this page" label is not a toggle there
    var sum = $("summary", toc);
    if (sum) sum.addEventListener("click", function (e) { if (!mq.matches) e.preventDefault(); });
    links.forEach(function (a) { a.addEventListener("click", function () { if (mq.matches) toc.removeAttribute("open"); }); });
    var set = function () {
      var line = window.innerHeight * 0.3, cur = 0;
      secs.forEach(function (s, i) { if (s && s.getBoundingClientRect().top <= line) cur = i; });
      if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) cur = secs.length - 1;
      links.forEach(function (a, i) { if (i === cur) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
    };
    var q = false;
    window.addEventListener("scroll", function () { if (q) return; q = true; requestAnimationFrame(function () { q = false; set(); }); }, { passive: true });
    set();
  })();

  /* 5. Timeline and stepper ------------------------------------ */
  $$(".timeline").forEach(function (tl) {
    var past = $("line.past", tl);
    var items = $$(".tl-item", tl);
    if (!motion || !past) { items.forEach(function (i) { if (!i.classList.contains("is-now")) i.classList.add("is-lit"); }); return; }
    var vertical = function () { return getComputedStyle($(".track", tl)).width === "2px"; };
    var len = 1000; // lines use pathLength="1000"
    gsap.set(past, { strokeDasharray: len, strokeDashoffset: len });
    gsap.to(past, {
      strokeDashoffset: 0, ease: "none",
      scrollTrigger: {
        trigger: tl, start: vertical() ? "top 70%" : "top 75%", end: vertical() ? "bottom 60%" : "top 30%", scrub: 0.6,
        onUpdate: function (self) {
          items.forEach(function (it, i) {
            if (it.classList.contains("is-now")) return;
            var at = items.length > 1 ? i / (items.length - 1) : 0;
            it.classList.toggle("is-lit", self.progress >= at * 0.98);
          });
        }
      }
    });
  });

  $$(".steps-wrap").forEach(function (steps) {
    var bar = $(".bar", steps);
    if (!motion || !bar) return;
    gsap.to(bar, { scaleX: 1, ease: "none", scrollTrigger: { trigger: steps, start: "top 80%", end: "bottom 60%", scrub: 0.6 } });
  });

  /* 6. Magnetic buttons, clocks, copy -------------------------------------- */
  if (motion && window.matchMedia("(hover: hover)").matches) {
    $$("[data-magnetic]").forEach(function (el) {
      var xTo = gsap.quickTo(el, "x", { duration: 0.6, ease: "elastic.out(1, 0.4)" });
      var yTo = gsap.quickTo(el, "y", { duration: 0.6, ease: "elastic.out(1, 0.4)" });
      el.addEventListener("mousemove", function (e) {
        var r = el.getBoundingClientRect();
        xTo((e.clientX - (r.left + r.width / 2)) * 0.3);
        yTo((e.clientY - (r.top + r.height / 2)) * 0.4);
      });
      el.addEventListener("mouseleave", function () { xTo(0); yTo(0); });
    });
  }

  (function clocks() {
    var els = $$("[data-tz]");
    if (!els.length || !window.Intl) return;
    var tick = function () {
      els.forEach(function (el) {
        try {
          el.textContent = new Intl.DateTimeFormat("en-GB", { hour: "2-digit", minute: "2-digit", timeZone: el.getAttribute("data-tz") }).format(new Date()) + (el.hasAttribute("data-tz-plain") ? "" : " local");
        } catch (e) { /* unknown time zone: leave the text as is */ }
      });
    };
    tick();
    setInterval(tick, 30000);
  })();

  /* Office locator: live status, time difference, map highlight, hours strip */
  (function locator() {
    var root = $("[data-locator]");
    if (!root || !window.Intl) return;
    // minutes east of UTC for a time zone at a given instant
    var offset = function (tz, d) {
      var p = new Intl.DateTimeFormat("en-US", { timeZone: tz, hourCycle: "h23", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" })
        .formatToParts(d).reduce(function (a, x) { a[x.type] = x.value; return a; }, {});
      var asUTC = Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour % 24, +p.minute);
      return Math.round((asUTC - Math.floor(d.getTime() / 60000) * 60000) / 60000);
    };
    var fmtDiff = function (m) {
      if (m === 0) return "same time as you";
      var a = Math.abs(m), h = Math.floor(a / 60), mm = a % 60;
      return (h ? h + "h" : "") + (mm ? (h ? " " : "") + mm + "m" : "") + (m > 0 ? " ahead of you" : " behind you");
    };
    var hhmm = function (mins) { mins = ((mins % 1440) + 1440) % 1440; return String(Math.floor(mins / 60)).padStart(2, "0") + ":" + String(mins % 60).padStart(2, "0"); };
    var cards = $$(".office[data-zone], .ox[data-zone]", root);
    var rows = $$(".hours-row", root);
    var pins = $$(".om-pin", root);

    var update = function () {
      var now = new Date();
      var me = -now.getTimezoneOffset();
      cards.forEach(function (c) {
        var tz = c.getAttribute("data-zone"), off = offset(tz, now);
        var local = new Date(now.getTime() + off * 60000);
        var mins = local.getUTCHours() * 60 + local.getUTCMinutes(), day = local.getUTCDay();
        var open = +c.getAttribute("data-open") * 60, close = +c.getAttribute("data-close") * 60;
        var isOpen = day >= 1 && day <= 5 && mins >= open && mins < close;
        $("[data-time]", c).textContent = hhmm(mins);
        $("[data-diff]", c).textContent = fmtDiff(off - me);
        var st = $("[data-status]", c);
        st.textContent = isOpen ? "Open now" : "Closed";
        st.classList.toggle("is-open", isOpen);
        st.title = "Office hours Mon–Fri " + hhmm(open) + "–" + hhmm(close) + " local";
      });
      // hours strip, in the visitor's time
      var spans = [];
      rows.forEach(function (r) {
        var off = offset(r.getAttribute("data-zone"), now);
        var s = +r.getAttribute("data-open") * 60 - off + me, e = +r.getAttribute("data-close") * 60 - off + me;
        s = ((s % 1440) + 1440) % 1440; e = s + (+r.getAttribute("data-close") - +r.getAttribute("data-open")) * 60;
        spans.push([s, e]);
        var t = $(".hours-track", r);
        t.innerHTML = "";
        [[s, Math.min(e, 1440)], e > 1440 ? [0, e - 1440] : null].forEach(function (seg) {
          if (!seg) return;
          var b = document.createElement("i"); b.className = "hours-bar";
          b.style.left = (seg[0] / 14.4) + "%"; b.style.width = ((seg[1] - seg[0]) / 14.4) + "%";
          t.appendChild(b);
        });
        t.title = r.querySelector(".hours-name").textContent + ": " + hhmm(s) + "–" + hhmm(e) + " your time";
      });
      // overlap of all offices (minute sampling handles midnight wrap)
      var first = -1, last = -1;
      for (var m = 0; m < 1440; m++) {
        var all = spans.every(function (sp) { return (m >= sp[0] && m < sp[1]) || (m + 1440 >= sp[0] && m + 1440 < sp[1]); });
        if (all) { if (first < 0) first = m; last = m; }
      }
      var best = $("[data-best]", root);
      $$(".hours-overlap", root).forEach(function (x) { x.remove(); });
      if (first >= 0) {
        best.innerHTML = "All offices are working <b>" + hhmm(first) + "–" + hhmm(last + 1) + "</b> your time, Mon–Fri.";
        rows.forEach(function (r) {
          var o = document.createElement("i"); o.className = "hours-overlap";
          o.style.left = (first / 14.4) + "%"; o.style.width = ((last + 1 - first) / 14.4) + "%";
          $(".hours-track", r).appendChild(o);
        });
      } else best.textContent = "";
      var nowEl = $(".hours-now", root), track = $(".hours-track", root);
      if (nowEl && track) {
        var grid = $(".hours-grid", root), gr = grid.getBoundingClientRect(), tr = track.getBoundingClientRect();
        var nm = now.getHours() * 60 + now.getMinutes();
        nowEl.style.left = (tr.left - gr.left + tr.width * nm / 1440) + "px";
      }
    };
    var ticks = $(".hours-ticks", root);
    if (ticks) [0, 6, 12, 18, 24].forEach(function (h) {
      var t = document.createElement("span"); t.textContent = String(h % 24).padStart(2, "0") + ":00"; t.style.left = (h / 24 * 100) + "%";
      if (h === 24) t.style.transform = "translateX(-100%)"; if (h === 0) t.style.transform = "none";
      ticks.appendChild(t);
    });
    // highlight: card / row hover ⇄ map pin
    var focus = function (key) {
      root.classList.toggle("has-focus", !!key);
      pins.concat(cards, rows, $$(".office--future", root)).forEach(function (el) { el.classList.toggle("is-on", !!key && el.getAttribute("data-office") === key); });
    };
    $$("[data-office]", root).forEach(function (el) {
      if (el.classList.contains("om-pin")) return;
      el.addEventListener("mouseenter", function () { focus(el.getAttribute("data-office")); });
      el.addEventListener("mouseleave", function () { focus(null); });
      el.addEventListener("focusin", function () { focus(el.getAttribute("data-office")); });
      el.addEventListener("focusout", function () { focus(null); });
    });
    // On the Offices page a map pin jumps to its office card
    pins.forEach(function (pin) {
      var card = document.getElementById("office-" + pin.getAttribute("data-office"));
      if (!card) return;
      pin.setAttribute("tabindex", "0"); pin.setAttribute("role", "link");
      pin.setAttribute("aria-label", "Go to " + (pin.querySelector(".om-label") || {}).textContent);
      var go = function () { card.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "center" }); card.focus({ preventScroll: true }); };
      pin.addEventListener("click", go);
      pin.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); } });
      pin.addEventListener("mouseenter", function () { focus(pin.getAttribute("data-office")); });
      pin.addEventListener("mouseleave", function () { focus(null); });
    });
    update();
    setInterval(update, 30000);
    window.addEventListener("resize", update);
  })();

  // About scenes follow each city's own clock: dawn 06-08, day 08-18, dusk 18-20, night otherwise
  (function skyPhase() {
    var scenes = $$("[data-s3d][data-zone]");
    if (!scenes.length || !window.Intl) return;
    var set = function () {
      scenes.forEach(function (el) {
        try {
          var h = +new Intl.DateTimeFormat("en-GB", { hour: "2-digit", hourCycle: "h23", timeZone: el.getAttribute("data-zone") }).format(new Date()) % 24;
          var ph = h >= 6 && h < 8 ? "dawn" : h >= 8 && h < 18 ? "day" : h >= 18 && h < 20 ? "dusk" : "night";
          if (el.getAttribute("data-phase") !== ph) el.setAttribute("data-phase", ph);
        } catch (e) { /* unknown time zone: the scene stays in daylight */ }
      });
    };
    set();
    setInterval(set, 60000);
  })();

  // Footer copyright year: 2027 now, and it moves on by itself each January
  $$("[data-year]").forEach(function (el) { el.textContent = Math.max(2027, new Date().getFullYear()); });

  // Looping illustrations only animate while they are on screen
  if ("IntersectionObserver" in window) {
    var loopIO = new IntersectionObserver(function (es) { es.forEach(function (e) { e.target.classList.toggle("is-offscreen", !e.isIntersecting); }); }, { rootMargin: "80px" });
    $$(".story-art, .ox-art, .ox-us-art, .vz3").forEach(function (el) { loopIO.observe(el); });
  }

  $$("[data-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var text = btn.getAttribute("data-copy");
      var label = $(".lbl", btn);
      var done = function () {
        btn.classList.add("is-done");
        var live = document.getElementById("copyLive");
        if (live) { live.textContent = ""; setTimeout(function () { live.textContent = "Address copied"; }, 30); }
        if (label) { var old = label.textContent; label.textContent = "Copied"; setTimeout(function () { label.textContent = old; btn.classList.remove("is-done"); }, 1800); }
      };
      if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(done, function () {});
      else {
        var ta = document.createElement("textarea"); ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0";
        document.body.appendChild(ta); ta.select();
        try { document.execCommand("copy"); done(); } catch (e) {}
        document.body.removeChild(ta);
      }
    });
  });

  /* 7. Enquiry form -----------------------------------------------------------
     Posts to /contact-submit with the same field names as the current site,
     so the existing server handler keeps working unchanged.                  */
  (function enquiry() {
    var f = document.getElementById("enqForm");
    if (!f) return;

    // Preselect the topic when arriving from a "Request a demo" link (?topic=…)
    var topic = new URLSearchParams(location.search).get("topic");
    var radios = $$('input[name="interest"]', f);
    if (topic) radios.forEach(function (r) { if (r.value === topic) r.checked = true; });
    // Arriving from an office card (?office=amsterdam): say where the inquiry goes and add it to the message
    var OFFICES = { "milton-keynes": "Milton Keynes office", "amsterdam": "Amsterdam office", "hyderabad": "Hyderabad office", "us": "US inquiries" };
    var office = OFFICES[new URLSearchParams(location.search).get("office")] || "";
    var toEl = document.getElementById("fxTo");
    if (office && toEl) { toEl.textContent = "To: " + office; toEl.hidden = false; }
    var val = function (id) { var el = document.getElementById(id); return el ? el.value.trim() : ""; };
    // Topics are multi-select: picked() lists every ticked topic, interest() the first (the server field takes one value)
    var picked = function () { return radios.filter(function (x) { return x.checked; }).map(function (x) { return x.value; }); };
    var interest = function () { return picked()[0] || ""; };

    // Hint under the message follows the topic; the box grows as you type
    var msgEl = document.getElementById("f_msg"), hint = document.getElementById("h_msg");
    var baseHint = hint ? hint.textContent : "";
    var HINTS = {
      "Staff augmentation": "Roles, how many people, and when they should start.",
      "BPO solutions": "The process, rough monthly volume, and the systems it runs on.",
      "IT consulting": "The system or project, and what is not working today.",
      "AI data centers": "Site or capacity you are planning, and the stage you are at.",
      "NetSuite managed services": "Your NetSuite setup, and what you need: support, fixes or new work.",
      "Dhi ADT": "Countries you hire in, and how many people.",
      "OpenDhi SEL": "The process you want to run, and the systems it touches.",
      "OpenDhi ONC": "How many staff would get cards, and what they spend on.",
      "Partnership or supplier onboarding": "Your company, and what you would like to offer or partner on.",
      "Something else": baseHint
    };
    var grow = function () { if (!msgEl) return; msgEl.style.height = "auto"; msgEl.style.height = Math.min(msgEl.scrollHeight + 2, 320) + "px"; };
    var setHint = function () { if (!hint) return; var ps = picked(); var t = ps.length === 1 ? HINTS[ps[0]] : (ps.length > 1 ? "A line on each: what you are looking at, and roughly how big." : ""); hint.textContent = t || baseHint; hint.classList.toggle("is-topic", !!t && t !== baseHint); };
    radios.forEach(function (r) { r.addEventListener("change", function () { setHint(); save(); }); });
    if (msgEl) msgEl.addEventListener("input", grow);
    var upd = function () { grow(); setHint(); };
    var whenVal = function () { var r = $$('input[name="when"]', f).filter(function (x) { return x.checked; })[0]; return r ? r.value : ""; };

    // Keep a draft on this device, so leaving the page does not lose what was typed
    var KEY = "nf-enquiry-draft", FIELDS = ["f_name", "f_email", "f_org", "f_phone", "f_msg"];
    var save = function () {
      try {
        var d = { topic: picked(), when: whenVal(), cc: (document.getElementById("f_cc") || {}).options ? document.getElementById("f_cc").options[document.getElementById("f_cc").selectedIndex].getAttribute("data-iso") : "" };
        FIELDS.forEach(function (id) { d[id] = val(id); });
        localStorage.setItem(KEY, JSON.stringify(d));
      } catch (e) {}
    };
    try {
      var dr = JSON.parse(localStorage.getItem(KEY) || "null");
      if (dr) {
        FIELDS.forEach(function (id) { var el = document.getElementById(id); if (el && !el.value && dr[id]) el.value = dr[id]; });
        if (!topic && dr.topic) { var dt = [].concat(dr.topic); radios.forEach(function (r) { if (dt.indexOf(r.value) > -1) r.checked = true; }); }
        if (dr.when) $$('input[name="when"]', f).forEach(function (r) { if (r.value === dr.when) r.checked = true; });
      }
    } catch (e) {}
    // Country calling code: picked from the visitor's time zone unless a draft says otherwise
    var cc = document.getElementById("f_cc");
    var ccIso = function () { var o = cc && cc.options[cc.selectedIndex]; return o ? o.getAttribute("data-iso") : ""; };
    var ccSet = function (iso) {
      if (!cc) return;
      for (var i = 0; i < cc.options.length; i++) if (cc.options[i].getAttribute("data-iso") === iso) { cc.selectedIndex = i; break; }
      ccShow();
    };
    var ccShow = function () {
      if (!cc) return;
      var b = $("[data-cc-iso]", f), c = $("[data-cc-code]", f);
      if (b) b.textContent = ccIso(); if (c) c.textContent = cc.value;
      var box = cc.closest(".fx-cc"), fld = cc.closest(".fx-field--phone");
      if (box && fld) fld.style.setProperty("--cc-w", box.offsetWidth + "px");   // floating label starts right of the picker
    };
    if (cc) {
      var tz = ""; try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ""; } catch (e) {}
      var TZ = { "Asia/Kolkata": "IN", "Asia/Calcutta": "IN", "Europe/London": "GB", "Europe/Amsterdam": "NL", "Europe/Brussels": "BE",
                 "Europe/Berlin": "DE", "Europe/Dublin": "IE", "Europe/Paris": "FR", "Europe/Warsaw": "PL", "Europe/Oslo": "NO",
                 "Europe/Stockholm": "SE", "Europe/Zurich": "CH", "Europe/Rome": "IT", "Asia/Dubai": "AE", "Asia/Muscat": "OM", "Asia/Hong_Kong": "HK" };
      var guess = TZ[tz] || (/^America\/(New_York|Chicago|Denver|Los_Angeles|Phoenix|Anchorage|Detroit)/.test(tz) ? "US" : "GB");
      var savedIso = null; try { savedIso = (JSON.parse(localStorage.getItem(KEY) || "null") || {}).cc; } catch (e) {}
      ccSet(savedIso || guess);
      cc.addEventListener("change", function () { ccShow(); var ph = document.getElementById("f_phone"); if (ph) { ph.removeAttribute("aria-invalid"); ph.focus(); } });
    }
    f.addEventListener("input", save);
    f.addEventListener("change", save);
    $$("input, textarea", f).forEach(function (el) { el.addEventListener("input", function () { el.removeAttribute("aria-invalid"); }); });
    upd();
    var card = f.closest(".fx"), done = card && $(".fx-done", card);

    var shownAt = performance.now(), inFlight = false;
    var status = document.getElementById("formStatus");
    var say = function (msg, kind) {
      if (!status) return;
      status.textContent = msg;
      status.className = "form-status" + (kind ? " is-" + kind : "");
    };
    var emailOk = function (mail) {
      // Same rule as the server (isValidEmail in src/lib/contact/enquiry.ts)
      var local = mail.split("@")[0];
      return mail.length <= 254 &&
        /^[A-Za-z0-9.!#$%&'*+\/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$/.test(mail) &&
        local.charAt(0) !== "." && local.charAt(local.length - 1) !== "." && mail.indexOf("..") === -1;
    };

    // Phone: the number as typed plus the chosen country code. A number typed or pasted with its own
    // "+" or "00" prefix is used as it is. Returns "+CC NATIONAL" or "" when it cannot be a real number
    // (national part 6-14 digits, whole number at most 15 digits, as E.164 allows).
    var fullPhone = function (ph) {
      if (!/^[+0-9\s().\-\/]+$/.test(ph)) return "";
      var raw = ph.replace(/[^\d+]/g, "");
      if (raw.indexOf("00") === 0) raw = "+" + raw.slice(2);
      if (raw.charAt(0) === "+") { var d = raw.slice(1).replace(/\D/g, ""); return d.length >= 8 && d.length <= 15 ? "+" + d : ""; }
      var nat = raw.replace(/\D/g, "").replace(/^0+/, "");                // drop the trunk 0 (07700… → 7700…)
      var code = cc ? cc.value : "";
      var total = code.replace(/\D/g, "").length + nat.length;
      return nat.length >= 6 && nat.length <= 14 && total <= 15 ? (code + " " + nat).trim() : "";
    };

    f.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var name = val("f_name"), mail = val("f_email"), phone = val("f_phone"), msg = val("f_msg"), org = val("f_org");
      $$("[aria-invalid]", f).forEach(function (el) { el.removeAttribute("aria-invalid"); });
      // Phone is optional; company is required. Every problem is flagged in one pass.
      var phoneFull = phone ? fullPhone(phone) : "";
      var bad = [];
      if (!name) bad.push("f_name");
      if (!mail || !emailOk(mail)) bad.push("f_email");
      if (!org) bad.push("f_org");
      if (phone && !phoneFull) bad.push("f_phone");
      if (!msg) bad.push("f_msg");
      if (bad.length) {
        bad.forEach(function (id) { var el = document.getElementById(id); if (el) el.setAttribute("aria-invalid", "true"); });
        say(bad.length > 1 ? "Please check the highlighted fields, then send again."
          : bad[0] === "f_email" ? "Please enter a valid email."
          : bad[0] === "f_phone" ? "Please check the phone number and the country code, or leave it empty."
          : bad[0] === "f_org" ? "Add your company name, then send again."
          : bad[0] === "f_name" ? "Add your name, then send again." : "Add a line about what you need, then send again.", "error");
        var first = document.getElementById(bad[0]); if (first) first.focus();
        return;
      }
      if (inFlight) return;
      inFlight = true;
      var submit = $('button[type="submit"]', f);
      if (submit) submit.disabled = true;
      say("Sending your inquiry…");

      var body = new URLSearchParams();
      body.set("name", name);
      body.set("organization", val("f_org"));
      body.set("email", mail);
      body.set("phone", phoneFull);
      body.set("interest", interest());
      var ps = picked();
      body.set("message", (office ? "For: " + office + "\n\n" : "") + (ps.length > 1 ? "Topics: " + ps.join(", ") + "\n\n" : "") + (whenVal() ? msg + "\n\nTimeline: " + whenVal() : msg));
      body.set("website", val("f_website")); // honeypot
      body.set("elapsed", ((performance.now() - shownAt) / 1000).toFixed(1));

      fetch("/contact-submit", {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8" },
        body: body.toString(),
        credentials: "same-origin"
      }).then(function (res) {
        return res.json().catch(function () { return { status: 0 }; }).then(function (data) { return { ok: res.ok, data: data }; });
      }).then(function (r) {
        if (r.ok && r.data.status === 1) {
          f.reset(); try { localStorage.removeItem(KEY); } catch (e) {} upd(); if (cc) ccSet(guess);
          say("Thank you. Your inquiry has reached our team and we will reply shortly.", "ok");
          if (done) {
            var nm = $("[data-name]", done); if (nm) nm.textContent = name ? ", " + name.split(" ")[0] : "";
            say(""); f.hidden = true; done.hidden = false;
            var top = card.getBoundingClientRect().top + window.scrollY - 110;
            if (lenis) lenis.scrollTo(top, { immediate: true }); else window.scrollTo(0, top);
            done.focus({ preventScroll: true });
          }
        } else {
          say((r.data && r.data.error) || "This didn't send. Your text is saved here. Please try again, email experts@newforceltd.com, or call us.", "error");
        }
      }).catch(function () {
        say("This didn't send. Your text is saved here. Check your connection and try again, email experts@newforceltd.com, or call us.", "error");
      }).then(function () {
        inFlight = false;
        if (submit) submit.disabled = false;
      });
    });
    var again = done && $("[data-again]", done);
    if (again) again.addEventListener("click", function () { done.hidden = true; f.hidden = false; say(""); var n = document.getElementById("f_name"); if (n) n.focus(); });
  })();

  /* Insights sign-up on service pages ---------------------------------------
     Posts to /contact-submit (the only form endpoint today) as an "Insights subscription",
     so each sign-up reaches the business mailbox. See PENDING in _src/partials/pv-insights.html. */
  $$("[data-nl]").forEach(function (f) {
    var input = $("input[type=email]", f), status = $(".nl-status", f), btn = $("button[type=submit]", f), shown = performance.now(), busy = false;
    var say = function (t, cls) { status.textContent = t; status.className = "nl-status" + (cls ? " " + cls : ""); };
    input.addEventListener("input", function () { input.removeAttribute("aria-invalid"); if (status.classList.contains("error")) say(""); });
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var mail = input.value.trim();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(mail)) { input.setAttribute("aria-invalid", "true"); say("Please enter a valid work email.", "error"); input.focus(); return; }
      if (busy) return; busy = true; btn.disabled = true; say("Signing you up…");
      var body = new URLSearchParams();
      body.set("name", "Insights subscriber");
      body.set("organization", "");
      body.set("email", mail);
      body.set("phone", "");
      var topics = $$("input[name=topic]:checked", f).map(function (c) { return c.value; });
      var product = f.getAttribute("data-product");
      if (product) {
        body.set("name", "Product updates subscriber");
        body.set("interest", "Product updates: " + product);
        body.set("message", "Please send me " + product + " updates when you ship. Signed up on " + location.pathname + ".");
      } else {
        body.set("interest", "Insights subscription");
        body.set("message", "Please send me Newforce insights when you publish. Topics: " + (topics.length ? topics.join(", ") : "all") + ". Signed up on " + location.pathname + ".");
      }
      body.set("website", ($("#nl-website", f) || {}).value || "");
      body.set("elapsed", ((performance.now() - shown) / 1000).toFixed(1));
      fetch("/contact-submit", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8" }, body: body.toString(), credentials: "same-origin" })
        .then(function (res) { return res.json().catch(function () { return { status: 0 }; }).then(function (d) { return { ok: res.ok, d: d }; }); })
        .then(function (r) {
          if (r.ok && r.d.status === 1) {
            var done = document.createElement("p"); done.className = "nl-done"; done.setAttribute("tabindex", "-1");
            done.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.7 2.7L16 9.8"/></svg><span></span>';
            done.lastChild.textContent = f.getAttribute("data-product") ? "You're on the list. We'll send " + f.getAttribute("data-product") + " updates to " + mail + "." : "You're on the list. We'll send insights to " + mail + " when we publish.";
            f.replaceWith(done); done.focus();
          } else { say((r.d && r.d.error) || "We couldn't sign you up just now. Please try again in a moment.", "error"); }
        })
        .catch(function () { say("We couldn't sign you up just now. Please check your connection and try again.", "error"); })
        .then(function () { busy = false; btn.disabled = false; });
    });
  });

  /* Our story line (About) ---------------------------------------------
     One orange line passes through every office on the timeline, loops between
     them, then carries on down the side margins to the end of the page. It
     draws itself as the page scrolls; with reduced motion it is drawn in full. */
  (function () {
    var list = $(".story-list"), main = $("#main");
    if (!list || !main) return;
    var NS = "http://www.w3.org/2000/svg";
    var svg = document.createElementNS(NS, "svg");
    svg.setAttribute("class", "swirl"); svg.setAttribute("aria-hidden", "true"); svg.setAttribute("focusable", "false");
    var ghost = document.createElementNS(NS, "path"); ghost.setAttribute("class", "swirl-ghost");
    var line = document.createElementNS(NS, "path"); line.setAttribute("class", "swirl-line");
    var halo = document.createElementNS(NS, "circle"); halo.setAttribute("class", "swirl-halo"); halo.setAttribute("r", "12");
    var head = document.createElementNS(NS, "circle"); head.setAttribute("class", "swirl-head"); head.setAttribute("r", "5");
    var scratch = document.createElementNS(NS, "path"); scratch.setAttribute("fill", "none"); scratch.setAttribute("stroke", "none");
    [ghost, line, halo, head, scratch].forEach(function (n) { svg.appendChild(n); });
    main.appendChild(svg);

    var items = $$(".story-item", list), dots = $$(".story-dot", list);
    var total = 0, samples = [], dotAt = [], mainTop = 0;

    function center(el) {
      var r = el.getBoundingClientRect(), m = main.getBoundingClientRect();
      return { x: r.left - m.left + r.width / 2, y: r.top - m.top + r.height / 2 };
    }
    function f(n) { return Math.round(n * 10) / 10; }
    // Straight segment written as a curve (the measuring code below only reads M, C and A).
    function seg(x1, y1, x2, y2) {
      return " C" + f(x1 + (x2 - x1) / 3) + " " + f(y1 + (y2 - y1) / 3) + " " + f(x1 + (x2 - x1) * 2 / 3) + " " + f(y1 + (y2 - y1) * 2 / 3) + " " + f(x2) + " " + f(y2);
    }
    // Move across the page between two sections: down, a round corner, across, a round corner, down.
    function cross(x1, y1, x2, y2) {
      var dir = x2 > x1 ? 1 : -1, mid = (y1 + y2) / 2;
      var r = Math.max(8, Math.min(56, (y2 - y1) / 2 - 2, Math.abs(x2 - x1) / 2));
      var out = "";
      if (mid - r > y1 + 0.5) out += seg(x1, y1, x1, mid - r);
      out += " A" + f(r) + " " + f(r) + " 0 0 " + (dir > 0 ? 0 : 1) + " " + f(x1 + dir * r) + " " + f(mid);
      out += seg(x1 + dir * r, mid, x2 - dir * r, mid);
      out += " A" + f(r) + " " + f(r) + " 0 0 " + (dir > 0 ? 1 : 0) + " " + f(x2) + " " + f(mid + r);
      if (y2 > mid + r + 0.5) out += seg(x2, mid + r, x2, y2);
      return out;
    }

    function build() {
      var mr = main.getBoundingClientRect();
      var W = main.clientWidth, H = main.scrollHeight;
      mainTop = mr.top + window.scrollY;
      svg.setAttribute("width", W); svg.setAttribute("height", H); svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      var narrow = W < 900;
      var pts = dots.map(center);
      var sec = list.closest("section");
      // Start just under the section heading, never through it
      var hd = $("h2", sec), floor = hd ? hd.getBoundingClientRect().bottom - mr.top + 14 : -Infinity;
      var y0s = Math.max(pts[0].y - (narrow ? 60 : 200), floor), lead = pts[0].y - y0s;
      var d = "M" + f(pts[0].x) + " " + f(y0s);
      d += " C" + f(pts[0].x) + " " + f(y0s + lead * 0.4) + " " + f(pts[0].x + (narrow ? 0 : 60)) + " " + f(y0s + lead * 0.7) + " " + f(pts[0].x) + " " + f(pts[0].y);

      // between offices: an S-curve with a loop in the middle (just a gentle wave on phones)
      for (var i = 1; i < pts.length; i++) {
        var a = pts[i - 1], b = pts[i], my = (a.y + b.y) / 2, mx = (a.x + b.x) / 2;
        if (narrow) {
          d += " C" + f(a.x + 16) + " " + f(a.y + (b.y - a.y) * 0.33) + " " + f(b.x - 16) + " " + f(a.y + (b.y - a.y) * 0.66) + " " + f(b.x) + " " + f(b.y);
          continue;
        }
        var r = 30, s = i % 2 ? 1 : -1, lx = mx + s * r;
        d += " C" + f(a.x) + " " + f(a.y + (my - a.y) * 0.55) + " " + f(lx + s * 70) + " " + f(my - r * 2.6) + " " + f(lx) + " " + f(my);
        var sw = s > 0 ? 1 : 0;
        d += " A" + r + " " + r + " 0 1 " + sw + " " + f(mx - s * r) + " " + f(my) + " A" + r + " " + r + " 0 1 " + sw + " " + f(lx) + " " + f(my);
        d += " C" + f(lx - s * 70) + " " + f(my + r * 2.6) + " " + f(b.x) + " " + f(b.y - (b.y - my) * 0.55) + " " + f(b.x) + " " + f(b.y);
      }

      // then down the rest of the page, in the side margins, crossing over between sections
      var last = pts[pts.length - 1];
      var wrap = $(".wrap", sec), wr = wrap.getBoundingClientRect();
      var contentLeft = wr.left - mr.left + parseFloat(getComputedStyle(wrap).paddingLeft);
      var after = [], el = sec.nextElementSibling;
      while (el) { if (el.matches("section")) after.push(el); el = el.nextElementSibling; }
      if (!narrow && contentLeft >= 40 && after.length) {
        var xs = [contentLeft * 0.5, W - contentLeft * 0.5], side = 1;
        var top = function (s) { return s.getBoundingClientRect().top - mr.top; };
        var y0 = top(after[0]);
        var padT = function (s) { return parseFloat(getComputedStyle(s).paddingTop) || 80; };
        var padB = function (s) { return parseFloat(getComputedStyle(s).paddingBottom) || 80; };
        // straight down the empty centre column first, then out to the margin in the gap between sections.
        // Every hand-over leaves and arrives vertically, so the turns are round, never a notch.
        var leaveY = y0 - Math.min(120, padB(sec) * 0.9), arriveY = y0 + padT(after[0]) * 0.75;
        d += " C" + f(last.x) + " " + f(last.y + 120) + " " + f(last.x) + " " + f(leaveY - 60) + " " + f(last.x) + " " + f(leaveY);
        d += cross(last.x, leaveY, xs[side], arriveY);
        for (var k = 0; k < after.length; k++) {
          var sTop = top(after[k]), sBot = sTop + after[k].offsetHeight, x = xs[side];
          var lastSec = k === after.length - 1;
          var endY = lastSec ? sTop + Math.min(after[k].offsetHeight * 0.5, 320) : sBot - padB(after[k]) * 0.75;
          var midY = (arriveY + endY) / 2, rr = Math.max(10, Math.min(22, contentLeft * 0.22)), ss = side ? -1 : 1;
          // gentle wave down the margin with one small loop (starts straight down, matching how it arrived)
          d += " C" + f(x) + " " + f(arriveY + 70) + " " + f(x - ss * 18) + " " + f(midY - 90) + " " + f(x) + " " + f(midY - rr);
          d += " A" + rr + " " + rr + " 0 1 " + (ss > 0 ? 1 : 0) + " " + f(x) + " " + f(midY + rr) + " A" + rr + " " + rr + " 0 1 " + (ss > 0 ? 1 : 0) + " " + f(x) + " " + f(midY - rr);
          d += " C" + f(x + ss * 26) + " " + f(midY + 40) + " " + f(x) + " " + f(endY - 60) + " " + f(x) + " " + f(endY);   // ends straight down, so the corner that follows is clean
          if (!lastSec) {
            var nTop = top(after[k + 1]), other = xs[1 - side];
            // cross over in the gap between the two sections: a smooth S that leaves and arrives vertically
            arriveY = nTop + padT(after[k + 1]) * 0.75;
            d += cross(x, endY, other, arriveY);
            side = 1 - side;
          }
        }
      } else {
        d += " C" + f(last.x) + " " + f(last.y + 60) + " " + f(last.x) + " " + f(last.y + 90) + " " + f(last.x) + " " + f(last.y + 120);
      }

      ghost.setAttribute("d", d); line.setAttribute("d", d);
      // Walk the path once and keep the points: [length, x, y]. Measuring the path is slow in browsers,
      // so nothing below (dot positions, the scroll-driven head) measures it again.
      samples = [];
      var STEP = 12;
      // Measure each curve on its own: one lookup on the full page-long path re-walks it from the start.
      var tok = d.match(/[MCA]|-?[\d.]+(?:e-?\d+)?/g), segs = [], cx = 0, cy = 0, ii = 0;
      while (ii < tok.length) {
        var cmd = tok[ii++], cnt = cmd === "M" ? 2 : cmd === "C" ? 6 : 7, nums = tok.slice(ii, ii + cnt); ii += cnt;
        if (cmd !== "M") segs.push("M" + cx + " " + cy + " " + cmd + nums.join(" "));
        cx = nums[cnt - 2]; cy = nums[cnt - 1];
      }
      scratch.setAttribute("d", segs[0] || d);
      var acc = 0, next = 0;
      segs.forEach(function (sd) {
        scratch.setAttribute("d", sd);
        var sl = scratch.getTotalLength();
        for (; next <= acc + sl; next += STEP) { var q = scratch.getPointAtLength(next - acc); samples.push([next, q.x, q.y]); }
        acc += sl;
      });
      total = acc;
      line.style.strokeDasharray = total + " " + total;
      var qe = scratch.getPointAtLength(scratch.getTotalLength()); samples.push([total, qe.x, qe.y]);
      dotAt = pts.map(function (p) {
        var best = 0, bd = Infinity;
        for (var j = 0; j < samples.length; j++) {
          var sx = samples[j][1] - p.x, sy = samples[j][2] - p.y, dd = sx * sx + sy * sy;
          if (dd < bd) { bd = dd; best = samples[j][0]; }
          if (samples[j][2] > p.y + 60 && bd < 400) break;
        }
        return best;
      });
      // Scroll position for each sample. Plain height would draw a loop all at once (it doubles back up),
      // so each step counts its downward move plus a share of its length, then each stretch between
      // offices is rescaled so the line still meets every office dot at the right moment.
      var anchors = [0].concat(dotAt.map(function (L) { return Math.round(L / STEP); }), [samples.length - 1])
        .filter(function (v, i, arr) { return i === 0 || v > arr[i - 1]; });
      var w = [0];
      for (var q2 = 1; q2 < samples.length; q2++) {
        var dy = samples[q2][2] - samples[q2 - 1][2];
        w.push(w[q2 - 1] + Math.max(dy, 0) + 0.45 * Math.hypot(samples[q2][1] - samples[q2 - 1][1], dy));
      }
      for (var ai = 1; ai < anchors.length; ai++) {
        var a0 = anchors[ai - 1], a1 = anchors[ai], ya = samples[a0][2], yb = Math.max(samples[a1][2], ya + 1), wa = w[a0], wb = w[a1] || wa + 1;
        for (var q3 = a0; q3 <= a1; q3++) samples[q3][3] = ya + (w[q3] - wa) / (wb - wa) * (yb - ya);
      }
      lastDrawn = -1; sy = window.scrollY;
      paint();
    }

    var vh = window.innerHeight, sy = window.scrollY, lastDrawn = -1;
    window.addEventListener("resize", function () { vh = window.innerHeight; });
    function paint() {
      if (!total) return;
      var drawn = total, j = samples.length;
      if (!reduced) {
        var target = sy + vh * 0.66 - mainTop, lo = 0, hi = samples.length;
        while (lo < hi) { var mid = (lo + hi) >> 1; if (samples[mid][3] > target) hi = mid; else lo = mid + 1; }
        j = lo; drawn = j ? samples[j - 1][0] : 0;
        // move smoothly between two samples instead of stepping
        if (j > 0 && j < samples.length) {
          var A = samples[j - 1], B = samples[j], t2 = (target - A[3]) / Math.max(1e-6, B[3] - A[3]);
          drawn = A[0] + Math.max(0, Math.min(1, t2)) * (B[0] - A[0]);
        }
      }
      if (drawn === lastDrawn) return;
      lastDrawn = drawn;
      line.style.strokeDashoffset = String(total - drawn);
      var showHead = !reduced && drawn > 0 && drawn < total - 1;
      head.style.display = halo.style.display = showHead ? "" : "none";
      if (showHead) {
        var s0 = samples[j - 1], s1 = samples[Math.min(j, samples.length - 1)], u = s1[0] > s0[0] ? (drawn - s0[0]) / (s1[0] - s0[0]) : 0;
        var hx = s0[1] + (s1[1] - s0[1]) * u, hy = s0[2] + (s1[2] - s0[2]) * u;
        head.setAttribute("cx", hx); head.setAttribute("cy", hy);
        halo.setAttribute("cx", hx); halo.setAttribute("cy", hy);
      }
      items.forEach(function (it, i) {
        var lit = !it.classList.contains("is-now") && drawn >= dotAt[i] - 2;
        if (it.classList.contains("is-lit") !== lit) it.classList.toggle("is-lit", lit);
      });
    }

    var queued = false;
    window.addEventListener("scroll", function () {
      sy = window.scrollY;   // read here, while layout is clean; reading it inside the frame forces a re-layout
      if (queued) return; queued = true;
      requestAnimationFrame(function () { queued = false; paint(); });
    }, { passive: true });
    var t, lastKey = "";
    var buildIfChanged = function () {
      var key = main.clientWidth + "x" + main.scrollHeight;
      if (key === lastKey) return;
      lastKey = key; build();
    };
    var rebuild = function () { clearTimeout(t); t = setTimeout(buildIfChanged, 200); };
    window.addEventListener("resize", rebuild);
    window.addEventListener("load", rebuild);
    if ("ResizeObserver" in window) new ResizeObserver(rebuild).observe(main);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(rebuild);
    rebuild();
  })();

  // Recalculate trigger positions once fonts and images have loaded
  if (hasGsap) window.addEventListener("load", function () { ScrollTrigger.refresh(); });
})();

/* ONC Prepaid Card: on touch screens a tap turns the card over (hover does it elsewhere) */
(function () {
  // Each tap (touch or pen) turns the card over and back again. Mouse users get the hover turn from CSS.
  var cards = document.querySelectorAll(".card-art .flipcard");
  for (var i = 0; i < cards.length; i++) (function (c) {
    var ptr = "mouse";
    c.addEventListener("pointerdown", function (e) { ptr = e.pointerType || "mouse"; });
    c.addEventListener("click", function (e) {
      var touchy = ptr !== "mouse" || (window.matchMedia && window.matchMedia("(hover: none)").matches);
      if (touchy || e.detail === 0) {                      // e.detail 0 = keyboard (Enter/Space)
        var on = c.classList.toggle("is-flipped");
        c.setAttribute("aria-pressed", on ? "true" : "false");
      }
      ptr = "mouse";
    });
  })(cards[i]);
})();

/* ADT and SEL illustrations: each is drawn on a fixed stage (1200x615 unless data-w/data-h say otherwise) and scaled to cover its box, so text stays sharp.
   Below 520px the box switches to a stacked layout on a 560px stage and grows to fit it. */
(function () {
  var boxes = Array.prototype.slice.call(document.querySelectorAll(".adti"));
  if (!boxes.length) return;
  var NARROW = 520, NW = 560;
  function fit(b) {
    var host = b.parentElement, w = host.clientWidth;
    if (!w) return;
    var stage = b.firstElementChild;
    var nAttr = b.getAttribute("data-narrow");
    if (w < (nAttr !== null ? +nAttr : NARROW)) {
      b.classList.add("is-narrow"); host.classList.add("adti-host-narrow");
      var s = w / NW;
      b.style.setProperty("--as", s); b.style.setProperty("--ax", "0px"); b.style.setProperty("--ay", "0px");
      b._h = Math.ceil(stage.offsetHeight * s);
      b.style.height = b._h + "px";
    } else {
      b.classList.remove("is-narrow"); host.classList.remove("adti-host-narrow"); b.style.height = ""; b._h = 0;
      var SW = +b.getAttribute("data-w") || 1200, SH = +b.getAttribute("data-h") || 615, h = host.clientHeight;
      var s2 = b.getAttribute("data-fit") === "contain" ? Math.min(w / SW, h / SH) : Math.max(w / SW, h / SH);
      var cap = +b.getAttribute("data-max"); if (cap && s2 > cap) s2 = cap;
      b.style.setProperty("--as", s2); b.style.setProperty("--ax", ((w - SW * s2) / 2) + "px"); b.style.setProperty("--ay", ((h - SH * s2) / 2) + "px");
    }
  }
  /* Stacked illustrations that sit side by side in one row take the height of the tallest,
     with the shorter ones centred, so the cards' text always starts on the same line. */
  var eqQueued = false, eqIds = 0;
  function equalize() {
    eqQueued = false;
    var rows = {};
    boxes.forEach(function (b) {
      if (!b._h) return;
      var item = b.parentElement.parentElement;            // the card in the grid
      var grid = item.parentElement; if (!grid) return;
      if (!grid._eqid) grid._eqid = ++eqIds;
      var key = grid._eqid + ":" + item.offsetTop;
      (rows[key] = rows[key] || []).push(b);
    });
    Object.keys(rows).forEach(function (k) {
      var g = rows[k], max = 0;
      g.forEach(function (b) { max = Math.max(max, b._h); });
      g.forEach(function (b) {
        b.style.height = (g.length > 1 ? max : b._h) + "px";
        b.style.setProperty("--ay", (g.length > 1 ? (max - b._h) / 2 : 0) + "px");
      });
    });
  }
  function queueEq() { if (!eqQueued) { eqQueued = true; requestAnimationFrame(equalize); } }
  function all() { boxes.forEach(fit); queueEq(); }
  if ("ResizeObserver" in window) { var ro = new ResizeObserver(function (es) { es.forEach(function (e) { var b = e.target.querySelector(".adti"); if (b) fit(b); }); queueEq(); }); boxes.forEach(function (b) { ro.observe(b.parentElement); }); }
  window.addEventListener("resize", all);
  window.addEventListener("load", all);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(all);
  all();
})();

/* Roles we staff board: cursor spotlight + top rule draw-in */
(function () {
  var boards = document.querySelectorAll("[data-bench], [data-inview]");
  if (!boards.length) return;
  boards.forEach(function (b) {
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting) { b.classList.add("is-in"); io.disconnect(); } });
      }, { threshold: 0.2 });
      io.observe(b);
    } else { b.classList.add("is-in"); }
    if (!b.hasAttribute("data-bench") || !window.matchMedia("(hover: hover)").matches) return;
    b.addEventListener("pointermove", function (e) {
      var r = b.getBoundingClientRect();
      b.style.setProperty("--mx", (e.clientX - r.left) + "px");
      b.style.setProperty("--my", (e.clientY - r.top) + "px");
    });
  });
})();

/* Closing CTA: glow follows the pointer, easing behind it */
(function () {
  if (!window.matchMedia("(hover: hover)").matches) return;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll(".cta--art").forEach(function (panel) {
    var tx = 0, ty = 0, x = 0, y = 0, raf = 0;
    function step() {
      x += (tx - x) * (reduce ? 1 : 0.12); y += (ty - y) * (reduce ? 1 : 0.12);
      panel.style.setProperty("--cx", x.toFixed(1) + "px");
      panel.style.setProperty("--cy", y.toFixed(1) + "px");
      raf = (Math.abs(tx - x) > 0.5 || Math.abs(ty - y) > 0.5) ? requestAnimationFrame(step) : 0;
    }
    panel.addEventListener("pointerenter", function (e) {
      var r = panel.getBoundingClientRect();
      x = tx = e.clientX - r.left; y = ty = e.clientY - r.top;
      panel.classList.add("is-hover"); step();
    });
    panel.addEventListener("pointermove", function (e) {
      var r = panel.getBoundingClientRect();
      tx = e.clientX - r.left; ty = e.clientY - r.top;
      if (!raf) raf = requestAnimationFrame(step);
    });
    panel.addEventListener("pointerleave", function () { panel.classList.remove("is-hover"); });
  });
})();

/* Closing CTA with sign-up band: keep the floating panels above the band */
(function () {
  document.querySelectorAll(".cta--nl").forEach(function (panel) {
    var band = panel.querySelector(".cta-nl"); if (!band) return;
    var set = function () { panel.style.setProperty("--nl-h", band.offsetHeight + "px"); };
    set();
    if ("ResizeObserver" in window) new ResizeObserver(set).observe(band); else window.addEventListener("resize", set);
  });
})();

/* Land hash links (e.g. "Talk to us" -> /contact#enquiry) on the target itself, after the page
   has settled, so the form is not left half a screen down by content that loads above it. */
(function () {
  var touched = false;
  ["wheel", "touchstart", "keydown", "mousedown"].forEach(function (ev) {
    window.addEventListener(ev, function () { touched = true; }, { passive: true, once: true });
  });
  function land() {
    var id = location.hash, t;
    if (!id || id.length < 2) return;
    try { t = document.querySelector(id); } catch (e) { return; }
    if (!t) return;
    var m = parseFloat(getComputedStyle(t).scrollMarginTop) || 92;
    window.scrollTo(0, Math.max(0, t.getBoundingClientRect().top + window.pageYOffset - m));
  }
  window.addEventListener("load", function () {
    setTimeout(function () { if (!touched) land(); }, 80);
    setTimeout(function () { if (!touched) land(); }, 700);
  });
  window.addEventListener("hashchange", function () { setTimeout(land, 0); });
})();
