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

  // 클래스 카드 클릭 → 상세 조회(참여자) / 관리(개설자) 페이지로 이동
  document.querySelectorAll(".class-card, .my-class-card").forEach(function (card) {
    card.addEventListener("click", function () {
      window.location.href = card.dataset.href || "class_detail.html";
    });
  });

  // 섹션 헤더 클릭 → 전체 목록으로 이동
  document.querySelectorAll(".section-header[data-href]").forEach(function (header) {
    header.addEventListener("click", function () {
      window.location.href = header.dataset.href;
    });
  });

  // 내가 개설한 클래스 카드 클릭 → 클래스 관리로 이동
  document.querySelectorAll(".manage-class-card").forEach(function (card) {
    card.addEventListener("click", function () {
      window.location.href = card.dataset.href;
    });
  });

  // 출석 체크하기 (스텁)
  document.querySelectorAll(".attend-check-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      console.log("출석 체크 플로우로 이동");
    });
  });

  // 클래스 개설 버튼 (스텁)
  document.querySelectorAll(".create-class-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      console.log("클래스 개설 플로우로 이동");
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

  // 마이페이지 메뉴 항목 클릭
  document.querySelectorAll(".mypage-list-item").forEach(function (item) {
    item.addEventListener("click", function () {
      if (item.dataset.href) {
        window.location.href = item.dataset.href;
      } else {
        console.log("이동:", item.dataset.nav || "");
      }
    });
  });

  // 선수 인증 시작하기 / 인증 요청하기
  document.querySelectorAll(".verify-start-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (btn.dataset.href) {
        window.location.href = btn.dataset.href;
      } else {
        console.log("선수 인증 신청 플로우로 이동");
      }
    });
  });

  // 종목 선택 드롭다운
  document.querySelectorAll(".select-field").forEach(function (field) {
    field.addEventListener("click", function () {
      field.closest(".select-group").classList.toggle("is-open");
    });
  });
  document.querySelectorAll(".select-option").forEach(function (opt) {
    opt.addEventListener("click", function () {
      var group = opt.closest(".select-group");
      group.querySelector(".select-value").textContent = opt.dataset.value;
      group.querySelectorAll(".select-option").forEach(function (o) {
        o.classList.remove("is-selected");
      });
      opt.classList.add("is-selected");
      group.classList.remove("is-open");
    });
  });

  // 파일 업로드 (스텁)
  document.querySelectorAll(".upload-box").forEach(function (box) {
    box.addEventListener("click", function () {
      console.log("파일 업로드 플로우로 이동");
    });
  });

  // 첨부 파일 삭제
  document.querySelectorAll(".file-remove-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var row = btn.closest(".file-row");
      if (row) row.remove();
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
