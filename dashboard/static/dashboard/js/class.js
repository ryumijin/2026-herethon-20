(function () {
  "use strict";

  // 북마크 토글
  document.querySelectorAll(".bookmark-btn").forEach(function (btn) {
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      btn.classList.toggle("is-bookmarked");
    });
  });

  // 필터 칩 선택 토글 (종목 / 지역 / 일정 / 난이도)
  document.querySelectorAll(".filter-chip").forEach(function (chip) {
    chip.addEventListener("click", function () {
      chip.classList.toggle("is-active");
    });
  });

  // 클래스 카드 클릭 → 상세 조회 이동 (스텁)
  document.querySelectorAll(".class-card, .my-class-card").forEach(function (card) {
    card.addEventListener("click", function () {
      console.log("클래스 상세로 이동:", card.dataset.title || "");
    });
  });

  // 클래스 개설 카드 클릭 → 작성 방식 선택으로 이동 (스텁)
  document.querySelectorAll(".add-class-card").forEach(function (card) {
    card.addEventListener("click", function () {
      console.log("클래스 개설 플로우로 이동");
    });
  });

  // 하단 탭 전환
  document.querySelectorAll(".nav-item").forEach(function (item) {
    item.addEventListener("click", function () {
      document.querySelectorAll(".nav-item").forEach(function (i) {
        i.classList.remove("active");
      });
      item.classList.add("active");
    });
  });
})();
