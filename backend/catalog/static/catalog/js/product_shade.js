"use strict";

const pendingShadeRequests = new WeakMap();

// Django Admin의 자동완성과 새로 추가된 Inline 모두에서 change를 처리한다.
django.jQuery(document).on("change", "#usages-group select[name$='-product']", async function () {
    const shade = this.closest(".inline-related").querySelector("select[data-shades-url]");
    const productId = this.value;
    if (!shade || shade.dataset.productId === productId) return;

    pendingShadeRequests.get(shade)?.abort();
    shade.dataset.productId = productId;
    shade.setCustomValidity("");
    shade.replaceChildren(new Option("제품을 먼저 선택하세요", ""));
    if (!productId) return;

    shade.options[0].text = "색상 불러오는 중…";
    shade.setCustomValidity("색상을 불러온 후 저장해 주세요.");
    const url = new URL(shade.dataset.shadesUrl, document.baseURI);
    url.searchParams.set("product", productId);
    const controller = new AbortController();
    pendingShadeRequests.set(shade, controller);
    try {
        const response = await fetch(url, { signal: controller.signal });
        if (!response.ok) throw new Error(response.statusText);
        const { shades } = await response.json();
        // 빠르게 제품을 변경했을 때 이전 요청이 현재 선택을 덮어쓰지 않게 한다.
        if (controller.signal.aborted) return;
        shade.options[0].text = shades.length ? "색상 선택 안 함" : "등록된 색상 없음";
        for (const { id, label } of shades) {
            shade.add(new Option(label, id));
        }
        shade.setCustomValidity("");
    } catch {
        if (controller.signal.aborted) return;
        delete shade.dataset.productId;
        shade.options[0].text = "색상 조회 실패 · 제품을 다시 선택하세요";
        shade.setCustomValidity("제품을 다시 선택해 주세요.");
    } finally {
        if (!controller.signal.aborted) pendingShadeRequests.delete(shade);
    }
});
