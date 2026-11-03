(() => {
  const icon = {
    grid: '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    search: '<circle cx="10.5" cy="10.5" r="7.5"/><path d="m16 16 5 5"/>',
    arrow: '<path d="M5 12h14m-6-6 6 6-6 6"/>',
    back: '<path d="M19 12H5m6-6-6 6 6 6"/>',
    external: '<path d="M14 4h6v6M20 4 10 14"/><path d="M10 4H4v16h16v-6"/>',
  };
  const svg = (n) =>
    `<svg viewBox="0 0 24 24" aria-hidden="true">${icon[n]}</svg>`;
  const esc = (s) =>
    String(s).replace(
      /[&<>"']/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[c],
    );
  const looks = window.TOMALOOK_LOOKS;
  const cfg = window.TOMALOOK_CONFIG;
  const art = (l, cls = "") =>
    `<div class="art ${l.art} ${cls}" aria-label="실제 룩 사진으로 교체할 시안용 이미지">${l.image ? `<img src="${esc(l.image)}" alt="${esc(l.celebrity)} ${esc(l.occasion)} 룩">` : `<span class="demo-label">SAMPLE IMAGE</span>`}<div class="art-label"><b>${l.mood.split(" ").join("<br>")}</b><small>${l.tag}</small></div></div>`;
  const card = (l) =>
    `<a class="look-card" href="detail.html?look=${l.id}" aria-label="${esc(l.celebrity)} ${esc(l.occasion)} 룩 상세 보기">${art(l)}<div class="card-copy"><div class="title"><h3>${esc(l.celebrity)}</h3>${svg("arrow")}</div><p>${esc(l.occasion)}<span>·</span>${esc(l.date)}</p></div></a>`;
  const shell = (inner) =>
    `<div class="shell"><aside class="rail" aria-label="주 메뉴"><a href="index.html" class="rail-mark" aria-label="투마루크 홈"><span class="eye-mark"><i></i><i></i></span></a><a class="rail-active" href="index.html#archive" aria-label="전체 룩 보기">${svg("grid")}</a><span class="rail-note">LOOK INTO THE LOOK.</span></aside><main class="content"><header class="topbar"><a href="index.html" aria-label="투마루크 홈"><div class="wordmark">TOMALOOK</div><div class="brand-sub">CELEBRITY MAKEUP ARCHIVE</div></a><span class="edition">LOOK INTO THE LOOK.</span></header>${inner}<footer class="foot"><b>TOMALOOK © 2026</b><span>레이아웃 확인용 시안<br>사진·행사·제품 조합은 실제 데이터가 아닙니다.</span></footer></main></div>`;
  const app = document.getElementById("app");
  const isDetail = /detail\.html$/.test(location.pathname);
  if (!isDetail) {
    app.innerHTML = shell(
      `<section class="hero hero-simple"><div><p class="hero-kicker">THE LOOK, AND WHAT’S IN IT.</p><h1>From ma fave,<span>to ma look</span></h1></div></section>${cfg.searchEnabled ? `<section class="search-stage" aria-label="룩 찾기"><p class="search-eyebrow">FIND YOUR NEXT LOOK</p><form class="searchbox searchbox-large" role="search">${svg("search")}<input id="look-search" type="search" placeholder="셀럽·브랜드·제품 검색" aria-label="룩 검색"><button type="submit" class="search-submit" aria-label="검색 결과 보기">${svg("arrow")}</button></form><p class="intro">궁금했던 셀럽 메이크업을 찾아보세요.</p></section>` : ""}<section class="archive" id="archive"><div class="archive-head"><div class="archive-title"><h2>Look Archive</h2><span class="count" id="look-count">06</span></div><span class="micro">ALL LOOKS</span></div><p class="search-status is-hidden" id="search-status" role="status"></p><div class="look-grid" id="look-grid">${looks.map(card).join("")}</div><div class="empty is-hidden" id="empty">검색 결과가 없어요.<br>다른 셀럽이나 제품명으로 찾아보세요.</div></section>`,
    );
    const input = document.getElementById("look-search");
    if (input) {
      input.closest("form").addEventListener("submit", (e) => {
        e.preventDefault();
        document
          .getElementById("archive")
          .scrollIntoView({ behavior: "smooth" });
      });
      input.addEventListener("input", () => {
        const q = input.value.trim().toLowerCase();
        const result = looks.filter((l) =>
          [
            l.celebrity,
            ...l.products.flatMap((p) => [p.brand, p.name, p.color]),
          ]
            .join(" ")
            .toLowerCase()
            .includes(q),
        );
        document.getElementById("look-grid").innerHTML = result
          .map(card)
          .join("");
        document.getElementById("look-count").textContent = String(
          result.length,
        ).padStart(2, "0");
        const status = document.getElementById("search-status");
        status.textContent = q
          ? `“${input.value.trim()}” 검색 결과 ${result.length}개`
          : "";
        status.classList.toggle("is-hidden", !q);
        document
          .getElementById("empty")
          .classList.toggle("is-hidden", result.length > 0);
      });
    }
  } else {
    document.body.classList.add("detail-page");
    const id = new URLSearchParams(location.search).get("look");
    const l = looks.find((x) => x.id === id) || looks[0];
    app.innerHTML = shell(
      `<a class="back" href="index.html#archive">${svg("back")} 룩 목록으로</a><div class="detail-layout"><div class="detail-media">${art(l, "detail-visual")}<p class="detail-caption">실제 룩 사진이 들어갈 영역입니다. 현재 이미지는 시안용입니다.</p></div><section class="detail-info"><span class="eyebrow">LOOK ARCHIVE / SAMPLE</span><h1>${esc(l.celebrity)}<br>${esc(l.occasion)} 메이크업</h1><p class="detail-meta">${esc(l.date)}<span>·</span>메이크업 룩</p><div class="product-head"><h2>사용 제품 정보</h2><span class="count">${String(l.products.length).padStart(2, "0")}</span></div>${l.products.map((p, i) => `<article class="product-card"><div class="part-line"><span class="part-dot" style="background:${p.swatch}"></span>${esc(p.part)}<span style="margin-left:auto;color:#b5aca2;font-size:9px;letter-spacing:1px">0${i + 1}</span></div><div class="product-main"><div class="swatch-box" aria-label="색상 예시"><span class="swatch" style="--swatch:${p.swatch}"></span></div><div><div class="product-brand">${esc(p.brand)}</div><h3 class="product-name">${esc(p.name)}</h3><div class="color-name">${esc(p.color)}</div></div></div>${p.description ? `<p class="product-description">${esc(p.description)}</p>` : ""}${p.url ? `<a class="solid-btn buy-demo" href="${esc(p.url)}" target="_blank" rel="noopener noreferrer sponsored">구매하러 가기 ${svg("external")}</a>` : cfg.showDemoPurchase ? `<button type="button" class="solid-btn buy-demo" data-demo="purchase">구매 링크 자리 ${svg("external")}</button><p class="purchase-note">버튼 스타일 예시 · 실제 구매 링크 미연결</p>` : ""}</article>`).join("")}${l.sourceUrl ? `<div class="detail-note"><a href="${esc(l.sourceUrl)}" target="_blank" rel="noopener noreferrer">원출처 보기 ${svg("external")}</a></div>` : ""}</section></div><section class="related"><h2>다른 룩도 둘러보세요</h2><div class="look-grid">${looks
        .filter((x) => x.id !== l.id)
        .slice(0, 3)
        .map(card)
        .join("")}</div></section>`,
    );
    document.querySelectorAll('[data-demo="purchase"]').forEach((b) =>
      b.addEventListener("click", () => {
        document.querySelector(".toast")?.remove();
        const t = document.createElement("div");
        t.className = "toast";
        t.setAttribute("role", "status");
        t.textContent =
          "구매 버튼 디자인 예시입니다. 실제 링크를 연결하면 해당 판매 페이지로 이동합니다.";
        document.body.appendChild(t);
        setTimeout(() => t.remove(), 4500);
      }),
    );
  }
})();
