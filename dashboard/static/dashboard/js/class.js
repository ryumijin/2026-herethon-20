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

  // 클래스 카드 클릭 → 상세 조회 페이지로 이동
  document.querySelectorAll(".class-card, .my-class-card").forEach(function (card) {
    card.addEventListener("click", function () {
      window.location.href = "class_detail.html";
    });
  });

  // 상세 페이지 뒤로가기
  document.querySelectorAll(".back-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      window.history.back();
    });
  });

  // 상세 페이지 신청하기 (스텁)
  document.querySelectorAll(".apply-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      console.log("클래스 신청 플로우로 이동");
    });
  });

  // 클래스 개설 카드 클릭 → 작성 방식 선택으로 이동 (스텁)
  document.querySelectorAll(".add-class-card").forEach(function (card) {
    card.addEventListener("click", function () {
      console.log("클래스 개설 플로우로 이동");
    });
  });

  // 마이페이지 메뉴 항목 클릭 (스텁)
  document.querySelectorAll(".mypage-list-item").forEach(function (item) {
    item.addEventListener("click", function () {
      console.log("이동:", item.dataset.nav || "");
    });
  });

  // 프로필 수정 버튼 (스텁)
  document.querySelectorAll(".profile-edit-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      console.log("프로필 수정 플로우로 이동");
    });
  });

  // 로그아웃 (스텁)
  document.querySelectorAll(".logout-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      console.log("로그아웃");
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
