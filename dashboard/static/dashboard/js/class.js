(function () {
  "use strict";

  // 북마크 토글
  document.querySelectorAll(".bookmark-btn").forEach(function (btn) {
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      btn.classList.toggle("is-bookmarked");
    });
  });

  // 헤더 돋보기 버튼 -> 검색창 펼치기/접기
  var classSearchToggleBtn = document.getElementById("classSearchToggleBtn");
  var classSearchBar = document.getElementById("classSearchBar");
  if (classSearchToggleBtn && classSearchBar) {
    classSearchToggleBtn.addEventListener("click", function () {
      var isHidden = classSearchBar.style.display === "none";
      classSearchBar.style.display = isHidden ? "flex" : "none";
      if (isHidden) {
        var input = document.getElementById("classSearchInput");
        if (input) input.focus();
      }
    });
  }

  // 검색어를 지웠을 때 자동으로 재검색해서 전체 목록 복원
  var classSearchInput = document.getElementById("classSearchInput");
  if (classSearchInput && classSearchInput.form) {
    classSearchInput.addEventListener("input", function () {
      if (classSearchInput.value.trim() === "") {
        classSearchInput.form.submit();
      }
    });
  }

  // 필터 칩 선택 토글 (종목 / 지역 / 일정 / 난이도)
  document.querySelectorAll(".filter-chip").forEach(function (chip) {
    chip.addEventListener("click", function () {
      chip.classList.toggle("is-active");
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
      if (card.dataset.href) window.location.href = card.dataset.href;
    });
  });

  // 출석 체크하기 (스텁)
  document.querySelectorAll(".attend-check-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      window.location.href = "class_participants.html#attendance";
    });
  });

  // 클래스 개설 버튼
  document.querySelectorAll(".create-class-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      window.location.href = "class_create_intent.html";
    });
  });

  // 뒤로가기: 지정된 이전 페이지가 있으면 항상 그 페이지로, 없으면 브라우저 방문 기록상 이전 페이지로 이동
  document.querySelectorAll(".back-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (btn.dataset.fallback) {
        window.location.href = btn.dataset.fallback;
      } else {
        window.history.back();
      }
    });
  });

  // 상세 페이지 신청하기 (스텁)
  document.querySelectorAll(".apply-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      console.log("클래스 신청 플로우로 이동");
    });
  });

  // 클래스 개설 카드 클릭 → 수업 방향 정하기로 이동
  document.querySelectorAll(".add-class-card").forEach(function (card) {
    card.addEventListener("click", function () {
      window.location.href = "class_create_intent.html";
    });
  });

  // 난이도 선택 시 해당 상세 설명 입력창만 표시
  document.querySelectorAll(".radio-group").forEach(function (group) {
    function update() {
      group.querySelectorAll(".radio-detail").forEach(function (d) {
        d.classList.remove("is-visible");
      });
      var checked = group.querySelector('input[type="radio"]:checked');
      if (checked) {
        var label = checked.closest(".radio-option");
        var next = label.nextElementSibling;
        if (next && next.classList.contains("radio-detail")) {
          next.classList.add("is-visible");
        }
      }
    }
    group.addEventListener("change", update);
    update();
  });

  // 글자 수 카운터
  document.querySelectorAll(".form-field").forEach(function (field) {
    var counter = field.querySelector(".char-count");
    var input = field.querySelector(".text-input, .textarea-input");
    if (counter && input) {
      var update = function () {
        counter.textContent = input.value.length;
      };
      input.addEventListener("input", update);
      update();
    }
  });

  // 커리큘럼 항목 삭제
  document.querySelectorAll(".curriculum-remove-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var item = btn.closest(".curriculum-form-item");
      if (item) item.remove();
    });
  });

  // 커리큘럼 추가 (스텁)
  document.querySelectorAll(".add-curriculum-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      console.log("커리큘럼 항목 추가");
    });
  });

  // 임시저장 / 홈으로
  document.querySelectorAll(".btn-secondary").forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (btn.dataset.href) {
        window.location.href = btn.dataset.href;
      } else {
        console.log(btn.textContent.trim() + " 클릭");
      }
    });
  });

  // 기본 정보 작성 → 운영 정보 작성으로 회차 수 전달
  var basicInfoNextBtn = document.getElementById("basicInfoNextBtn");
  if (basicInfoNextBtn) {
    basicInfoNextBtn.addEventListener("click", function () {
      var sessionCount = document.querySelectorAll(".curriculum-form-item").length;
      localStorage.setItem("classSessionCount", String(sessionCount));
    });
  }

  // 운영 정보 작성: 이전 단계에서 설정한 회차 수 반영
  var sessionCountInput = document.getElementById("sessionCountInput");
  if (sessionCountInput) {
    var savedCount = localStorage.getItem("classSessionCount");
    if (savedCount) sessionCountInput.value = savedCount;
  }

  // 모집 인원 스테퍼
  document.querySelectorAll(".stepper").forEach(function (stepper) {
    var valueEl = stepper.querySelector(".stepper-value");
    stepper.querySelectorAll(".stepper-btn").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var current = parseInt(valueEl.textContent, 10) || 0;
        var next = current + (btn.dataset.step === "minus" ? -1 : 1);
        if (next < 1) next = 1;
        valueEl.textContent = next;
      });
    });
  });

  // 주소 검색 필드 클릭 → 주소 검색 시트로 이동
  document.querySelectorAll(".address-search-field").forEach(function (field) {
    field.addEventListener("click", function () {
      window.location.href = "class_create_address.html";
    });
  });

  // 주소 검색 시트: 바깥 영역 클릭 시 닫기
  document.querySelectorAll(".scrim").forEach(function (scrim) {
    scrim.addEventListener("click", function () {
      window.history.back();
    });
  });

  // 주소 검색 결과 선택 → 운영 정보 작성으로 복귀
  document.querySelectorAll(".address-result-item").forEach(function (item) {
    item.addEventListener("click", function () {
      localStorage.setItem(
        "selectedAddress",
        JSON.stringify({ name: item.dataset.name, address: item.dataset.address })
      );
      window.location.href = "class_create_schedule.html";
    });
  });

  // 운영 정보 작성: 선택된 주소 반영
  var addressField = document.querySelector(".address-search-field span");
  if (addressField) {
    var savedAddress = null;
    try {
      savedAddress = JSON.parse(localStorage.getItem("selectedAddress"));
    } catch (e) {
      savedAddress = null;
    }
    if (savedAddress && savedAddress.address) {
      addressField.textContent = savedAddress.address;
    }
  }

  // 공지 작성 버튼 → 공지 작성 페이지로 이동
  var createNoticeBtn = document.getElementById("createNoticeBtn");
  if (createNoticeBtn) {
    createNoticeBtn.addEventListener("click", function () {
      window.location.href = "class_notice_create.html";
    });
  }

  // 공지 목록: 새로 등록된 공지 반영
  var noticeList = document.getElementById("noticeList");
  if (noticeList) {
    var savedNotices = [];
    try {
      savedNotices = JSON.parse(localStorage.getItem("classNotices")) || [];
    } catch (e) {
      savedNotices = [];
    }
    savedNotices
      .slice()
      .reverse()
      .forEach(function (notice) {
        var item = document.createElement("div");
        item.className = "notice-item";
        item.innerHTML =
          '<div class="notice-item-top">' +
          '<span class="notice-title"></span>' +
          '<button class="notice-more-btn" aria-label="더보기"><img src="../../static/dashboard/icons/icon=more-line.png" alt="" /></button>' +
          "</div>" +
          '<div class="notice-date"></div>' +
          '<p class="notice-body"></p>';
        item.querySelector(".notice-title").textContent = notice.title;
        item.querySelector(".notice-date").textContent = notice.date;
        item.querySelector(".notice-body").textContent = notice.body;
        noticeList.insertBefore(item, noticeList.firstChild);
      });
  }

  // 공지 작성 → 등록하기
  var noticeSubmitBtn = document.getElementById("noticeSubmitBtn");
  if (noticeSubmitBtn) {
    noticeSubmitBtn.addEventListener("click", function () {
      var titleInput = document.getElementById("noticeTitleInput");
      var bodyInput = document.getElementById("noticeBodyInput");
      var title = titleInput ? titleInput.value.trim() : "";
      var body = bodyInput ? bodyInput.value.trim() : "";
      if (!title || !body) {
        console.log("제목과 내용을 입력해 주세요.");
        return;
      }
      var notices = [];
      try {
        notices = JSON.parse(localStorage.getItem("classNotices")) || [];
      } catch (e) {
        notices = [];
      }
      var today = new Date();
      notices.push({
        title: title,
        body: body,
        date: today.getMonth() + 1 + "월 " + today.getDate() + "일",
      });
      localStorage.setItem("classNotices", JSON.stringify(notices));
      window.location.href = "class_notices.html";
    });
  }

  // 클래스 게시 확인 모달 열기/닫기
  var publishConfirmOverlay = document.getElementById("publishConfirmOverlay");
  var openPublishConfirmBtn = document.getElementById("openPublishConfirmBtn");
  var publishCancelBtn = document.getElementById("publishCancelBtn");
  if (openPublishConfirmBtn && publishConfirmOverlay) {
    openPublishConfirmBtn.addEventListener("click", function () {
      publishConfirmOverlay.classList.add("is-open");
    });
  }
  if (publishCancelBtn && publishConfirmOverlay) {
    publishCancelBtn.addEventListener("click", function () {
      publishConfirmOverlay.classList.remove("is-open");
    });
  }

  // 닫기(X) 버튼
  document.querySelectorAll(".close-btn[data-href]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      window.location.href = btn.dataset.href;
    });
  });

  // 다음 / 미리보기 등 폼 제출
  document.querySelectorAll(".btn-primary").forEach(function (btn) {
    if (btn.id === "intentSubmitBtn" || btn.id === "noticeSubmitBtn" || btn.id === "openPublishConfirmBtn") return;
    btn.addEventListener("click", function () {
      if (btn.dataset.href) {
        window.location.href = btn.dataset.href;
      } else {
        console.log(btn.textContent.trim() + " 클릭");
      }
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
        console.log("이동:", btn.textContent.trim());
      }
    });
  });

  // 수업 방향 정하기: 칩 단일 선택
  document.querySelectorAll(".choice-chip-row").forEach(function (row) {
    row.querySelectorAll(".choice-chip").forEach(function (chip) {
      chip.addEventListener("click", function () {
        row.querySelectorAll(".choice-chip").forEach(function (c) {
          c.classList.remove("is-selected");
        });
        chip.classList.add("is-selected");
      });
    });
  });

  // 수업 방향 정하기 → 기본 정보 작성으로 답변 전달
  var intentSubmitBtn = document.getElementById("intentSubmitBtn");
  if (intentSubmitBtn) {
    intentSubmitBtn.addEventListener("click", function () {
      var sportChip = document.querySelector("#sportChips .choice-chip.is-selected");
      var strengthChip = document.querySelector("#strengthChips .choice-chip.is-selected");
      var levelRadio = document.querySelector('#levelRadios input[name="intent-level"]:checked');
      var goalInput = document.getElementById("goalInput");

      localStorage.setItem(
        "classIntent",
        JSON.stringify({
          sport: sportChip ? sportChip.dataset.value : "",
          title: strengthChip ? strengthChip.dataset.value : "",
          level: levelRadio ? levelRadio.value : "",
          goal: goalInput ? goalInput.value : "",
        })
      );
      window.location.href = "class_create.html";
    });
  }

  // 기본 정보 작성: 이전 단계 답변 반영
  var sportValueEl = document.getElementById("sportValue");
  if (sportValueEl) {
    var savedIntent = null;
    try {
      savedIntent = JSON.parse(localStorage.getItem("classIntent"));
    } catch (e) {
      savedIntent = null;
    }
    if (savedIntent) {
      if (savedIntent.sport) sportValueEl.textContent = savedIntent.sport;
      var classNameInput = document.getElementById("classNameInput");
      if (classNameInput && savedIntent.title) {
        classNameInput.value = savedIntent.title;
        classNameInput.dispatchEvent(new Event("input"));
      }
      var classGoalInput = document.getElementById("classGoalInput");
      if (classGoalInput && savedIntent.goal) classGoalInput.value = savedIntent.goal;
      if (savedIntent.level) {
        var levelInput = document.querySelector('input[name="level"][value="' + savedIntent.level + '"]');
        if (levelInput) {
          levelInput.checked = true;
          levelInput.closest(".radio-group").dispatchEvent(new Event("change"));
        }
      }
    }
  }

  // 종목 선택 드롭다운
  document.querySelectorAll(".select-toggle, .select-value").forEach(function (el) {
    el.addEventListener("click", function () {
      el.closest(".select-group").classList.toggle("is-open");
    });
  });
  document.querySelectorAll(".select-option").forEach(function (opt) {
    opt.addEventListener("click", function () {
      var group = opt.closest(".select-group");
      group.querySelectorAll(".select-option").forEach(function (o) {
        o.classList.remove("is-selected");
      });
      opt.classList.add("is-selected");
      group.classList.remove("is-open");

      var valueInput = group.querySelector(".select-value-input");
      if (opt.dataset.custom === "true" && valueInput) {
        group.classList.add("is-custom");
        valueInput.value = "";
        valueInput.focus();
      } else {
        group.classList.remove("is-custom");
        group.querySelector(".select-value").textContent = opt.dataset.value;
        if (valueInput) valueInput.value = opt.dataset.value;
      }
    });
  });

  // 종목 직접 입력 필드에서 바로 타이핑
  document.querySelectorAll(".select-value-input").forEach(function (input) {
    input.addEventListener("click", function (e) {
      e.stopPropagation();
    });
  });

  // 첨부 파일 미리보기 (실제 파일 input의 change 이벤트로 표시)
  document.querySelectorAll(".upload-box").forEach(function (box) {
    var fileInput = document.getElementById(box.getAttribute("for"));
    if (!fileInput) return;
    fileInput.addEventListener("change", function () {
      var file = fileInput.files && fileInput.files[0];
      var row = document.getElementById("proofFileRow");
      if (!row) return;
      if (file) {
        var nameEl = document.getElementById("proofFileName");
        var sizeEl = document.getElementById("proofFileSize");
        if (nameEl) nameEl.textContent = file.name;
        if (sizeEl) sizeEl.textContent = (file.size / (1024 * 1024)).toFixed(1) + "MB";
        row.style.display = "flex";
      } else {
        row.style.display = "none";
      }
    });
  });

  // 첨부 파일 삭제
  document.querySelectorAll(".file-remove-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var row = btn.closest(".file-row");
      var group = btn.closest(".field-group");
      var fileInput = group && group.querySelector('input[type="file"]');
      if (fileInput) fileInput.value = "";
      if (row) row.style.display = "none";
    });
  });

  // 선수 프로필 수정하기 (스텁)
  document.querySelectorAll(".status-link-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      console.log("선수 프로필 수정 플로우로 이동");
    });
  });

  // 프로필 수정 버튼 -> 프로필 수정 페이지(오버레이) 열기
  document.querySelectorAll(".profile-edit-btn").forEach(function (btn) {
    btn.addEventListener("click", function (e) {
      var overlay = document.getElementById("profile-edit-form");
      if (!overlay) return;
      e.preventDefault();
      overlay.classList.add("is-open");
    });
  });

  // 프로필 수정 페이지 닫기(뒤로가기)
  var profileEditCloseBtn = document.getElementById("profileEditCloseBtn");
  if (profileEditCloseBtn) {
    profileEditCloseBtn.addEventListener("click", function () {
      var overlay = document.getElementById("profile-edit-form");
      if (overlay) overlay.classList.remove("is-open");
    });
  }

  // 다른 페이지에서 #profile-edit-form 앵커로 바로 들어온 경우 자동으로 열기
  if (window.location.hash === "#profile-edit-form") {
    var editOverlay = document.getElementById("profile-edit-form");
    if (editOverlay) editOverlay.classList.add("is-open");
  }

  // 로그아웃 (스텁)
  document.querySelectorAll(".logout-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      console.log("로그아웃");
    });
  });

  // 참여자 관리 탭 전환
  document.querySelectorAll(".tab-item").forEach(function (tab) {
    tab.addEventListener("click", function () {
      var row = tab.parentElement;
      row.querySelectorAll(".tab-item").forEach(function (t) {
        t.classList.remove("active");
      });
      tab.classList.add("active");

      var panelName = tab.dataset.tab;
      document.querySelectorAll(".tab-panel").forEach(function (panel) {
        panel.classList.toggle("active", panel.dataset.panel === panelName);
      });
    });
  });

  // URL 해시로 특정 탭 열기 (예: class_participants.html#attendance)
  if (window.location.hash) {
    var targetTab = document.querySelector('.tab-item[data-tab="' + window.location.hash.slice(1) + '"]');
    if (targetTab) targetTab.click();
  }

  // 회차 선택 (스텁: 표시만 전환)
  document.querySelectorAll(".session-chip").forEach(function (chip) {
    chip.addEventListener("click", function () {
      var row = chip.parentElement;
      row.querySelectorAll(".session-chip").forEach(function (c) {
        c.classList.remove("is-selected");
      });
      chip.classList.add("is-selected");
    });
  });

  // 출석 상태 토글
  document.querySelectorAll(".attend-toggle").forEach(function (toggle) {
    toggle.querySelectorAll(".attend-toggle-btn").forEach(function (btn) {
      btn.addEventListener("click", function () {
        toggle.querySelectorAll(".attend-toggle-btn").forEach(function (b) {
          b.classList.remove("is-active");
        });
        btn.classList.add("is-active");
      });
    });
  });

  // 하단 탭 전환
  document.querySelectorAll(".nav-item").forEach(function (item) {
    item.addEventListener("click", function () {
      if (item.dataset.href) {
        window.location.href = item.dataset.href;
        return;
      }
      document.querySelectorAll(".nav-item").forEach(function (i) {
        i.classList.remove("active");
      });
      item.classList.add("active");
    });
  });
})();
