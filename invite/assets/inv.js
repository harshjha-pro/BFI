/* Bfiluxe illustrated invitation engine (shared by /invite/<design>/).
   envelope → tap the seal → flap opens, card rises → cover + music → sections.
   Everything on these pages is a sample: names are fictional, dates are always in the future
   and RSVPs are never sent anywhere. Music is an original tune generated in the browser. */
(() => {
  const C = window.INV || {};
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const html = document.documentElement;
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const params = new URLSearchParams(location.search);
  const rnd = (a, b) => a + Math.random() * (b - a);

  /* ---------- dates: always N days from today ---------- */
  const at = (n, t = "00:00") => { const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() + +n); const [h, m] = t.split(":"); d.setHours(+h, +m); return d; };
  const LOC = () => (html.lang === "hi" ? "hi-IN" : "en-IN");
  const fmt = (d, o) => d.toLocaleDateString(LOC(), o);
  function paintDates() {
    $$("[data-d]").forEach((el) => {
      const d = at(el.dataset.d, el.dataset.t || "00:00"), f = el.dataset.f || "long";
      if (f === "long") el.textContent = fmt(d, { weekday: "long", day: "numeric", month: "long", year: "numeric" });
      else if (f === "short") el.textContent = fmt(d, { day: "numeric", month: "long", year: "numeric" });
      else if (f === "day") el.textContent = String(d.getDate()).padStart(2, "0");
      else if (f === "month") el.textContent = fmt(d, { month: "short" });
      else if (f === "year") el.textContent = d.getFullYear();
      else if (f === "when") el.textContent = fmt(d, { weekday: "long", day: "numeric", month: "long" }) + " · " + d.toLocaleTimeString(LOC(), { hour: "numeric", minute: "2-digit" });
    });
  }

  /* ---------- language: English / हिंदी ---------- */
  const T = $$("[data-hi]");
  T.forEach((el) => { el.dataset.en = el.innerHTML; });
  function setLang(l) {
    html.lang = l === "hi" ? "hi" : "en-IN";
    T.forEach((el) => { el.innerHTML = l === "hi" ? el.dataset.hi : el.dataset.en; });
    $$("[data-lang]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.lang === l));
    paintDates();
    try { localStorage.setItem("bfx.inv.lang", l); } catch {}
  }
  $$("[data-lang]").forEach((b) => b.addEventListener("click", () => setLang(b.dataset.lang)));
  let startLang = params.get("lang") || "en"; try { startLang = params.get("lang") || localStorage.getItem("bfx.inv.lang") || "en"; } catch {}
  setLang(startLang === "hi" ? "hi" : "en");

  /* ---------- countdown ---------- */
  const cd = $("[data-countdown]");
  if (cd) {
    const target = at(cd.dataset.cdD, cd.dataset.cdT || "19:30");
    const tick = () => {
      let s = Math.max(0, Math.floor((target - Date.now()) / 1000));
      const v = [Math.floor(s / 86400), Math.floor(s / 3600) % 24, Math.floor(s / 60) % 60, s % 60];
      $$("b", cd).forEach((b, i) => { const t = String(v[i]).padStart(2, "0"); if (b.textContent !== t) b.textContent = t; });
    };
    tick(); setInterval(tick, 1000);
  }

  /* ---------- add to calendar (.ics) and directions ---------- */
  const ics = (ev) => {
    const d = at(ev.d, ev.t), e = new Date(d.getTime() + (ev.h || 3) * 3600e3);
    const z = (x) => x.toISOString().replace(/[-:]/g, "").replace(/\.\d+/, "");
    return ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Bfiluxe//Invitation//EN", "BEGIN:VEVENT", `UID:${Date.now()}-${ev.d}@bfiluxe.com`, `DTSTAMP:${z(new Date())}`,
      `DTSTART:${z(d)}`, `DTEND:${z(e)}`, `SUMMARY:${ev.name} · ${C.couple}`, `LOCATION:${ev.where}`, "END:VEVENT", "END:VCALENDAR"].join("\r\n");
  };
  $$("[data-cal]").forEach((b) => b.addEventListener("click", () => {
    const ev = C.events[+b.dataset.cal];
    const url = URL.createObjectURL(new Blob([ics(ev)], { type: "text/calendar" }));
    const a = Object.assign(document.createElement("a"), { href: url, download: ev.name.replace(/\W+/g, "-") + ".ics" });
    document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 4000);
  }));

  /* ---------- scroll reveal ---------- */
  const io = "IntersectionObserver" in window ? new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -12% 0px" }) : null;
  $$(".reveal, .ev").forEach((el) => (io ? io.observe(el) : el.classList.add("in")));

  /* ---------- scratch to reveal the date ---------- */
  function scratch(box) {
    const c = $("canvas", box), x = c.getContext("2d");
    const size = () => { const r = box.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio || 1); c.width = r.width * dpr; c.height = r.height * dpr; x.scale(dpr, dpr);
      const g = x.createLinearGradient(0, 0, r.width, r.height); (C.foil || ["#b8892f", "#f3dc93", "#b07f28", "#e9cd7c"]).forEach((col, i, a) => g.addColorStop(i / (a.length - 1), col));
      x.fillStyle = g; x.fillRect(0, 0, r.width, r.height);
      for (let i = 0; i < 140; i++) { x.fillStyle = `rgba(255,255,255,${rnd(.05, .25)})`; x.fillRect(rnd(0, r.width), rnd(0, r.height), 1.2, 1.2); }
      x.fillStyle = "rgba(60,30,10,.55)"; x.font = '500 9px "Tenor Sans",sans-serif'; x.textAlign = "center"; x.fillText("SCRATCH", r.width / 2, r.height / 2 + 3);
      x.globalCompositeOperation = "destination-out"; x.fillStyle = "#000"; return r; };
    let r = size(), down = false, n = 0;
    const pt = (e) => { const b = c.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top]; };
    const rub = (e) => { if (!down) return; const [px, py] = pt(e); x.beginPath(); x.arc(px, py, r.width * .12, 0, 7); x.fill(); if (++n % 8 === 0) check(); };
    const check = () => { const d = x.getImageData(0, 0, c.width, c.height).data; let clear = 0; for (let i = 3; i < d.length; i += 64) if (d[i] < 40) clear++; if (clear / (d.length / 64) > .45) done(); };
    const done = () => { if (box.classList.contains("done")) return; box.classList.add("done"); if (!$$(".scr:not(.done)").length) { $("[data-scratch-done]")?.classList.add("show"); burst(); } };
    c.addEventListener("pointerdown", (e) => { down = true; c.setPointerCapture(e.pointerId); rub(e); });
    c.addEventListener("pointermove", rub);
    c.addEventListener("pointerup", () => { down = false; check(); });
    c.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); done(); } });
  }
  $$(".scr").forEach(scratch);

  /* ---------- petals ---------- */
  const cv = $("canvas.petals"), cx = cv?.getContext("2d"); let W, H, P = [], petalsOn = false;
  const P_ = C.petals || { colors: ["#e8a33d", "#f2c14e", "#d4762c"], count: 22 };
  const resize = () => { if (!cv) return; const dpr = Math.min(2, devicePixelRatio || 1); W = innerWidth; H = innerHeight; cv.width = W * dpr; cv.height = H * dpr; cx.setTransform(dpr, 0, 0, dpr, 0, 0); };
  const mk = (top) => ({ x: rnd(0, W), y: top ? rnd(-H, 0) : rnd(-40, -10), s: rnd(6, 12), vy: rnd(.35, .9), vx: rnd(-.3, .3), r: rnd(0, 6.3), vr: rnd(-.02, .02), sw: rnd(0, 6.3), c: P_.colors[Math.floor(rnd(0, P_.colors.length))], gold: Math.random() < .18 });
  function frame() {
    if (!petalsOn) return; cx.clearRect(0, 0, W, H);
    for (const p of P) {
      p.sw += .02; p.x += p.vx + Math.sin(p.sw) * .4; p.y += p.vy; p.r += p.vr;
      if (p.y > H + 20) Object.assign(p, mk(false));
      cx.save(); cx.translate(p.x, p.y); cx.rotate(p.r); cx.globalAlpha = .85;
      if (p.gold) { cx.fillStyle = "#e9c46a"; cx.beginPath(); cx.arc(0, 0, p.s * .18, 0, 7); cx.fill(); }
      else { cx.fillStyle = p.c; cx.beginPath(); cx.ellipse(0, 0, p.s * .55, p.s * .32 * (.6 + .4 * Math.abs(Math.cos(p.sw))), 0, 0, 7); cx.fill(); }
      cx.restore();
    }
    requestAnimationFrame(frame);
  }
  function startPetals() { if (!cv || still) return; resize(); P = Array.from({ length: P_.count }, () => mk(true)); petalsOn = true; frame(); }
  function burst() { if (!cv || still) return; for (let i = 0; i < 26; i++) P.push(Object.assign(mk(false), { x: W / 2 + rnd(-60, 60), y: H / 2, vy: rnd(-2.5, 1), vx: rnd(-2.5, 2.5) })); setTimeout(() => { P.splice(P_.count); }, 9000); }
  addEventListener("resize", resize);

  /* ---------- music: an original tune made live in the browser ---------- */
  const mb = $("[data-music]"); let ac, master, playing = false, timer, step = 0, nextT = 0;
  const M = C.music;
  const SCALES = { bilawal: [0, 2, 4, 5, 7, 9, 11], yaman: [0, 2, 4, 6, 7, 9, 11], kafi: [0, 2, 3, 5, 7, 9, 10], pentatonic: [0, 2, 4, 7, 9] };
  const freq = (deg) => { const sc = SCALES[M.scale] || SCALES.bilawal, n = sc.length, o = Math.floor(deg / n), i = ((deg % n) + n) % n; return M.root * Math.pow(2, o + sc[i] / 12); };
  function voice(f, t, dur) {
    const o = ac.createOscillator(), g = ac.createGain(), inst = M.inst;
    o.type = { shehnai: "sawtooth", flute: "sine", santoor: "triangle" }[inst] || "sine";
    o.frequency.setValueAtTime(f, t);
    if (inst === "shehnai") { const lp = ac.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 1700; lp.Q.value = .7; o.connect(lp); lp.connect(g); } else o.connect(g);
    if (inst !== "santoor") { const v = ac.createOscillator(), vg = ac.createGain(); v.frequency.value = 5.2; vg.gain.value = f * .006; v.connect(vg).connect(o.frequency); v.start(t); v.stop(t + dur + .3); }
    const pk = { shehnai: .15, flute: .2, santoor: .25 }[inst] || .2, pluck = inst === "santoor";
    g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(pk, t + (pluck ? .01 : .06));
    g.gain.exponentialRampToValueAtTime(.0001, t + (pluck ? Math.max(.5, dur * 1.4) : dur + .08));
    g.connect(master); o.start(t); o.stop(t + dur + 1.5);
    if (pluck && Math.random() < .5) voice(f * 2, t + .07, dur * .5);
  }
  function drum(t, low) {
    const o = ac.createOscillator(), g = ac.createGain(); o.type = "sine";
    o.frequency.setValueAtTime(low ? 110 : 190, t); o.frequency.exponentialRampToValueAtTime(low ? 55 : 120, t + .18);
    g.gain.setValueAtTime(low ? .45 : .2, t); g.gain.exponentialRampToValueAtTime(.0001, t + (low ? .35 : .15));
    o.connect(g).connect(master); o.start(t); o.stop(t + .4);
  }
  function drone() {
    for (const [f, a] of [[M.root / 2, .07], [M.root * .75, .045], [M.root, .03]]) {
      const o = ac.createOscillator(), g = ac.createGain(), l = ac.createOscillator(), lg = ac.createGain();
      o.type = "sine"; o.frequency.value = f; g.gain.value = a; l.frequency.value = rnd(.1, .25); lg.gain.value = a * .5;
      l.connect(lg).connect(g.gain); o.connect(g).connect(master); o.start(); l.start(); drone.on = true;
    }
  }
  function schedule() {
    const beat = 60 / M.tempo;
    while (nextT < ac.currentTime + .25) {
      const [deg, len] = M.melody[step % M.melody.length];
      if (deg !== null) voice(freq(deg), nextT, len * beat * .95);
      if (M.tabla) { const pos = M.melody.slice(0, step % M.melody.length).reduce((a, n) => a + n[1], 0); for (let b = 0; b < len; b++) { const bp = (pos + b) % 4; if (bp === 0 || bp === 2) drum(nextT + b * beat, bp === 0); } }
      nextT += len * beat; step++;
    }
  }
  function playMusic(on) {
    if (!mb || !M) return; playing = on; mb.setAttribute("aria-pressed", on); mb.setAttribute("aria-label", on ? "Pause music" : "Play music");
    if (on) {
      ac = ac || new (window.AudioContext || window.webkitAudioContext)(); ac.resume();
      if (!master) { master = ac.createGain(); master.connect(ac.createDynamicsCompressor()).connect(ac.destination); }
      master.gain.cancelScheduledValues(ac.currentTime); master.gain.setValueAtTime(.0001, ac.currentTime); master.gain.exponentialRampToValueAtTime(.7, ac.currentTime + 1.5);
      if (M.drone && !drone.on) drone();
      nextT = ac.currentTime + .15; clearInterval(timer); timer = setInterval(schedule, 90); schedule();
    } else if (ac) { master.gain.setTargetAtTime(.0001, ac.currentTime, .2); clearInterval(timer); }
  }
  mb?.addEventListener("click", () => playMusic(!playing));
  document.addEventListener("visibilitychange", () => { if (document.hidden && playing) { playMusic(false); playMusic.resume = true; } else if (!document.hidden && playMusic.resume) { playMusic.resume = false; playMusic(true); } });

  /* ---------- envelope ---------- */
  const env = $("[data-env]");
  html.classList.add("locked");
  function begin() { html.classList.remove("locked"); html.classList.add("opened"); startPetals(); }
  function open(silent) {
    if (!env || env.classList.contains("opening")) return;
    if (!silent) playMusic(true);
    const sp = still ? 0 : 1;
    env.classList.add("opening");
    setTimeout(() => env.classList.add("flap-down"), 520 * sp);
    setTimeout(() => env.classList.add("rise"), 900 * sp);
    setTimeout(() => env.classList.add("out"), 1900 * sp);
    setTimeout(() => { begin(); env.classList.add("gone"); }, 3000 * sp);
    setTimeout(() => env.remove(), 4000 * sp);
  }
  addEventListener("scroll", () => html.classList.toggle("past", scrollY > innerHeight * .6), { passive: true });
  if (env) {
    env.addEventListener("click", () => open(false));
    env.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(false); } });
    if (params.get("open") === "1" || params.get("preview") === "1") setTimeout(() => open(true), 400);
  } else begin();

  /* ---------- RSVP (sample: nothing is sent) ---------- */
  const f = $("form.rsvp");
  if (f) {
    const out = $("output", f), inp = $("[name=guests]", f);
    $$(".step button", f).forEach((b) => b.addEventListener("click", () => { const v = Math.min(12, Math.max(1, +inp.value + +b.dataset.step)); inp.value = v; out.textContent = v; }));
    $$("[name=coming]", f).forEach((r) => r.addEventListener("change", () => { $("[data-if-yes]", f).hidden = r.value !== "yes" || !r.checked; }));
    f.addEventListener("submit", (e) => {
      e.preventDefault();
      if (!f.reportValidity()) return;
      const yes = f.coming.value === "yes";
      const t = $("[data-thanks]"); $("[data-thanks-name]", t).textContent = (f.elements["name"].value || "").trim().split(" ")[0];
      $("[data-thanks-yes]", t).hidden = !yes; $("[data-thanks-no]", t).hidden = yes;
      f.hidden = true; t.classList.add("show"); if (yes) burst();
    });
  }

  /* ---------- share ---------- */
  $$("[data-share]").forEach((b) => b.addEventListener("click", async () => {
    const data = { title: document.title, text: C.shareText, url: location.href.split("?")[0] };
    if (navigator.share) { try { await navigator.share(data); return; } catch { return; } }
    location.href = "https://wa.me/?text=" + encodeURIComponent(C.shareText + " " + data.url);
  }));
})();
