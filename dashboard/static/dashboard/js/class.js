(function () {
  "use strict";

  // 클래스 개설/수정 폼의 상세정보·커리큘럼 입력창: 수동 리사이즈 대신 입력한 내용만큼 자동으로 높이 조절
  function autoGrowTextarea(el) {
    el.style.height = "auto";
    el.style.height = el.scrollHeight + "px";
  }
  var AUTOGROW_SELECTOR = "#id_description, .curriculum-desc-input, #id_career_description";
  document.querySelectorAll(AUTOGROW_SELECTOR).forEach(autoGrowTextarea);
  document.addEventListener("input", function (e) {
    if (e.target.matches && e.target.matches(AUTOGROW_SELECTOR)) {
      autoGrowTextarea(e.target);
    }
  });

  // 클래스 개설/수정 폼: 대표 이미지 선택 시 바로 미리보기
  (function () {
    var input = document.getElementById("coverImageInput");
    var preview = document.getElementById("coverImagePreviewImg");
    var icon = document.getElementById("coverImageIcon");
    var title = document.getElementById("coverImageTitle");
    var hint = document.getElementById("coverImageHint");
    if (!input || !preview) return;

    input.addEventListener("change", function () {
      var file = input.files && input.files[0];
      if (!file) return;
      preview.src = URL.createObjectURL(file);
      preview.style.display = "block";
      if (icon) icon.style.display = "none";
      if (hint) hint.style.display = "none";
      if (title) title.textContent = "이미지 변경";
    });
  })();

  // 회원가입: 활동 지역 선택 바텀시트 열기/닫기 + 검색 + 선택
  (function () {
    var trigger = document.getElementById("signupRegionTrigger");
    var sheet = document.getElementById("signupRegionSheet");
    var scrim = document.getElementById("signupRegionScrim");
    var searchInput = document.getElementById("signupRegionSearchInput");
    var regionInput = document.getElementById("id_region");
    if (!trigger || !sheet) return;

    function openSheet() {
      sheet.style.display = "flex";
      if (scrim) scrim.style.display = "block";
    }
    function closeSheet() {
      sheet.style.display = "none";
      if (scrim) scrim.style.display = "none";
    }

    trigger.addEventListener("click", openSheet);
    if (scrim) scrim.addEventListener("click", closeSheet);

    document.querySelectorAll("#signupRegionResultList .venue-result-item").forEach(function (item) {
      item.addEventListener("click", function () {
        if (regionInput) regionInput.value = item.dataset.name;
        closeSheet();
      });
    });

    if (searchInput) {
      searchInput.addEventListener("input", function () {
        var q = searchInput.value.trim();
        document.querySelectorAll("#signupRegionResultList .venue-result-item").forEach(function (item) {
          var match = !q || item.dataset.name.indexOf(q) !== -1;
          item.style.display = match ? "block" : "none";
        });
      });
    }
  })();

  // 글자수 카운터 (실제 input/textarea의 maxlength 기준으로 실시간 반영)
  document.querySelectorAll(".char-count[data-count-for]").forEach(function (counter) {
    var input = document.getElementById(counter.dataset.countFor);
    if (!input) return;
    input.addEventListener("input", function () {
      counter.textContent = input.value.length;
    });
  });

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

  // 필터 칩 선택 토글 - 클래스 목록의 종목/지역/일정/난이도 필터 트리거(버튼)만 해당하며,
  // 바텀시트 안의 옵션 링크(<a class="filter-chip">)는 실제 이동이므로 건드리지 않는다.
  document.querySelectorAll("button.filter-chip").forEach(function (chip) {
    if (["sportFilterTrigger", "regionFilterTrigger", "scheduleFilterTrigger", "levelFilterTrigger", "sportCustomToggle"].indexOf(chip.id) !== -1) {
      return;
    }
    chip.addEventListener("click", function () {
      chip.classList.toggle("is-active");
    });
  });

  // 종목 필터의 "기타(직접입력)" 칩 -> 종목명 입력 폼 펼치기/접기
  (function () {
    var toggle = document.getElementById("sportCustomToggle");
    var form = document.getElementById("sportCustomForm");
    if (!toggle || !form) return;
    toggle.addEventListener("click", function () {
      var isHidden = form.style.display === "none";
      form.style.display = isHidden ? "flex" : "none";
      if (isHidden) {
        var input = form.querySelector('input[type="text"]');
        if (input) input.focus();
      }
    });
  })();

  // 클래스 목록: 종목/지역/일정/난이도 필터 바텀시트 열기/닫기(공용 스크림) + 지역 검색
  (function () {
    var scrim = document.getElementById("filterSheetScrim");
    var sheets = {
      sport: document.getElementById("sportSheet"),
      region: document.getElementById("regionSheet"),
      schedule: document.getElementById("scheduleSheet"),
      level: document.getElementById("levelSheet"),
    };
    var triggers = {
      sport: document.getElementById("sportFilterTrigger"),
      region: document.getElementById("regionFilterTrigger"),
      schedule: document.getElementById("scheduleFilterTrigger"),
      level: document.getElementById("levelFilterTrigger"),
    };
    if (!scrim) return;

    function closeAllSheets() {
      Object.keys(sheets).forEach(function (key) {
        if (sheets[key]) sheets[key].style.display = "none";
      });
      scrim.style.display = "none";
    }
    function openSheet(key) {
      closeAllSheets();
      if (sheets[key]) {
        sheets[key].style.display = "flex";
        scrim.style.display = "block";
      }
    }

    Object.keys(triggers).forEach(function (key) {
      if (triggers[key]) {
        triggers[key].addEventListener("click", function () {
          openSheet(key);
        });
      }
    });
    scrim.addEventListener("click", closeAllSheets);

    var regionSearchInput = document.getElementById("regionSheetSearchInput");
    if (regionSearchInput) {
      regionSearchInput.addEventListener("input", function () {
        var q = regionSearchInput.value.trim();
        document.querySelectorAll("#regionResultList .venue-result-item").forEach(function (item) {
          var match = !q || item.dataset.name.indexOf(q) !== -1;
          item.style.display = match ? "block" : "none";
        });
      });
    }
  })();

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
  // (단, 클래스 개설/수정 폼에서 운영 정보 단계에 있을 때는 페이지를 떠나지 않고 바로 이전 단계로 돌아간다)
  document.querySelectorAll(".back-btn").forEach(function (btn) {
    btn.addEventListener("click", function (e) {
      var operationStep = document.getElementById("classOperationStep");
      var basicStep = document.getElementById("classBasicStep");
      if (operationStep && basicStep && operationStep.style.display !== "none" && basicStep.style.display === "none") {
        e.preventDefault();
        operationStep.style.display = "none";
        basicStep.style.display = "block";
        var progressFill = document.getElementById("classFormProgressFill");
        if (progressFill) progressFill.style.width = "100%";
        window.scrollTo(0, 0);
        return;
      }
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

  // 모집 인원 스테퍼 (클래스 개설 폼의 모집인원 버튼은 별도의 전용 핸들러가 처리하므로 여기서 제외 - 안 그러면 두 핸들러가 겹쳐서 줄이기를 눌러도 +1/-1이 상쇄돼 버린다)
  document.querySelectorAll(".stepper").forEach(function (stepper) {
    var valueEl = stepper.querySelector(".stepper-value");
    stepper.querySelectorAll(".stepper-btn").forEach(function (btn) {
      if (btn.id === "capacityMinusBtn" || btn.id === "capacityPlusBtn") return;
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

  // 공지 작성 화면 열기/닫기 (실제 폼, 같은 페이지 내 전환)
  var openNoticeCreateBtn = document.getElementById("openNoticeCreateBtn");
  var noticeListView = document.getElementById("noticeListView");
  var noticeCreateView = document.getElementById("noticeCreateView");
  if (openNoticeCreateBtn && noticeListView && noticeCreateView) {
    openNoticeCreateBtn.addEventListener("click", function () {
      noticeListView.style.display = "none";
      noticeCreateView.style.display = "block";
    });
  }
  var noticeCreateCancelBtn = document.getElementById("noticeCreateCancelBtn");
  if (noticeCreateCancelBtn && noticeListView && noticeCreateView) {
    noticeCreateCancelBtn.addEventListener("click", function () {
      noticeCreateView.style.display = "none";
      noticeListView.style.display = "block";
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

  // 게시하기 제출 → 실제 게시 처리 후, 바로 이동하지 않고 게시 완료 화면을 보여준다
  var publishForm = document.getElementById("publishForm");
  var publishCompleteOverlay = document.getElementById("publishCompleteOverlay");
  if (publishForm && publishCompleteOverlay) {
    publishForm.addEventListener("submit", function (e) {
      e.preventDefault();
      var formData = new FormData(publishForm);
      fetch(publishForm.action, {
        method: "POST",
        body: formData,
        credentials: "same-origin",
      }).then(function (res) {
        if (res.ok || res.redirected) {
          if (publishConfirmOverlay) publishConfirmOverlay.classList.remove("is-open");
          publishCompleteOverlay.classList.add("is-open");
        } else {
          publishForm.submit();
        }
      }).catch(function () {
        publishForm.submit();
      });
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

        // 종목 칩 중 "기타(직접 입력)"을 고르면 텍스트 입력창을 보여주고, 아니면 숨긴다
        if (row.id === "intentSportChips") {
          var customInput = document.getElementById("intentSportCustomInput");
          if (customInput) {
            customInput.style.display = chip.dataset.custom === "true" ? "block" : "none";
          }
        }
      });
    });
  });

  // 수업 방향 정하기 → 클래스 정보 작성 폼으로 답변 반영 (실제 폼, 같은 페이지 내 전환)
  var classIntentSubmitBtn = document.getElementById("classIntentSubmitBtn");
  if (classIntentSubmitBtn) {
    function proceedToStep2() {
      var strengthChip = document.querySelector("#intentStrengthChips .choice-chip.is-selected");
      var levelRadio = document.querySelector('#intentLevelRadios input[name="intent-level"]:checked');
      var goalInput = document.getElementById("intentGoalInput");

      if (levelRadio) {
        var levelInput = document.querySelector('input[name="level"][value="' + levelRadio.value + '"]');
        if (levelInput) levelInput.checked = true;
      }
      if (goalInput && goalInput.value) {
        var descInput = document.getElementById("id_description");
        if (descInput) descInput.value = goalInput.value;
      }
      if (strengthChip) {
        var introInput = document.getElementById("id_one_line_intro");
        if (introInput) {
          introInput.value = strengthChip.dataset.value + " 중심의 클래스입니다.";
          introInput.dispatchEvent(new Event("input"));
        }
      }

      document.getElementById("classIntentStep").style.display = "none";
      document.getElementById("classIntentFooter").style.display = "none";
      document.getElementById("classFormStep").style.display = "block";
      var progressFill = document.getElementById("classFormProgressFill");
      if (progressFill) progressFill.style.width = "100%";
      window.scrollTo(0, 0);
    }

    function showIntentSportError(message) {
      var errorEl = document.getElementById("intentSportError");
      if (errorEl) {
        errorEl.textContent = message;
        errorEl.style.display = "block";
      }
    }

    classIntentSubmitBtn.addEventListener("click", function () {
      var errorEl = document.getElementById("intentSportError");
      if (errorEl) errorEl.style.display = "none";

      var sportChip = document.querySelector("#intentSportChips .choice-chip.is-selected");
      if (!sportChip) {
        showIntentSportError("종목을 선택해 주세요.");
        return;
      }

      var sportSelect = document.getElementById("id_sport");

      if (sportChip.dataset.custom === "true") {
        var customInput = document.getElementById("intentSportCustomInput");
        var customName = customInput ? customInput.value.trim() : "";
        if (!customName) {
          showIntentSportError("종목명을 입력해 주세요.");
          if (customInput) customInput.focus();
          return;
        }

        var csrfInput = document.querySelector('input[name="csrfmiddlewaretoken"]');
        var body = new URLSearchParams();
        body.set("name", customName);
        if (csrfInput) body.set("csrfmiddlewaretoken", csrfInput.value);

        classIntentSubmitBtn.disabled = true;
        fetch("/classes/sports/quick-create/", {
          method: "POST",
          body: body,
          credentials: "same-origin",
        })
          .then(function (res) {
            return res.json().then(function (data) {
              return { ok: res.ok, data: data };
            });
          })
          .then(function (result) {
            classIntentSubmitBtn.disabled = false;
            if (!result.ok) {
              showIntentSportError(result.data.error || "종목을 등록하지 못했습니다.");
              return;
            }
            if (sportSelect) {
              var option = sportSelect.querySelector('option[value="' + result.data.id + '"]');
              if (!option) {
                option = document.createElement("option");
                option.value = result.data.id;
                option.textContent = result.data.name;
                sportSelect.appendChild(option);
              }
              sportSelect.value = result.data.id;
            }
            proceedToStep2();
          })
          .catch(function () {
            classIntentSubmitBtn.disabled = false;
            showIntentSportError("종목을 등록하지 못했습니다. 다시 시도해 주세요.");
          });
        return;
      }

      if (sportSelect) sportSelect.value = sportChip.dataset.value;
      proceedToStep2();
    });
  }

  // 커리큘럼 회차 추가/삭제 입력 (실제 curriculum 필드와 동기화)
  (function () {
    var list = document.getElementById("curriculumFormList");
    var addBtn = document.getElementById("addCurriculumBtn");
    var hiddenField = document.getElementById("id_curriculum");
    var classForm = document.getElementById("classForm");
    if (!list || !hiddenField) return;

    var removeIconSrc = addBtn ? addBtn.dataset.removeIcon || "" : "";

    function renumber() {
      list.querySelectorAll(".curriculum-form-item").forEach(function (item, idx) {
        item.querySelector(".index-label").textContent = (idx + 1) + "회차 ·";
      });
    }

    function makeRow(title, desc) {
      var item = document.createElement("div");
      item.className = "curriculum-form-item";
      item.innerHTML =
        '<div class="curriculum-form-row">' +
        '<span class="index-label"></span>' +
        '<input class="text-input curriculum-title-input" type="text" placeholder="회차 제목" />' +
        '<button type="button" class="curriculum-remove-btn" aria-label="삭제">' +
        '<img src="' + removeIconSrc + '" alt="" />' +
        "</button>" +
        "</div>" +
        '<textarea class="textarea-input curriculum-desc-input" rows="2" placeholder="회차 설명을 적어주세요."></textarea>';
      item.querySelector(".curriculum-title-input").value = title || "";
      item.querySelector(".curriculum-desc-input").value = desc || "";
      item.querySelector(".curriculum-remove-btn").addEventListener("click", function () {
        item.remove();
        renumber();
      });
      return item;
    }

    // 첫 회차는 삭제 버튼 없이 시작
    var firstItem = list.querySelector(".curriculum-form-item");
    if (firstItem) {
      var removeBtn = firstItem.querySelector(".curriculum-remove-btn");
      if (removeBtn) removeBtn.remove();
    }

    // 기존 저장된 값이 있으면(수정 시 재진입 등) 파싱해서 행으로 복원
    var existing = hiddenField.value.trim();
    if (existing) {
      var weeksRaw = existing.indexOf("###GOAL###") !== -1 ? existing.split("###GOAL###")[0] : existing;

      // 목표(GOAL)/준비물(PREP) 구간도 잃어버리지 않도록 보관해뒀다가 제출 시 다시 붙인다
      if (existing.indexOf("###GOAL###") !== -1) {
        var afterGoal = existing.split("###GOAL###")[1] || "";
        var goalParts = afterGoal.split("###PREP###");
        hiddenField.dataset.goal = goalParts[0] || "";
        var prepRaw = goalParts[1] || "";
        var prepInputEl = document.getElementById("prepItemsInput");
        if (prepInputEl && prepRaw) {
          prepInputEl.value = prepRaw.split("||").filter(Boolean).join(", ");
        }
      }

      var weeks = weeksRaw.split("||").filter(function (w) {
        return w.trim() !== "";
      });
      if (weeks.length) {
        list.innerHTML = "";
        weeks.forEach(function (week, idx) {
          var parts = week.split("::");
          var row = makeRow(parts[0], parts[1]);
          if (idx > 0) {
            // keep remove button on rows after the first
          } else {
            var rb = row.querySelector(".curriculum-remove-btn");
            if (rb) rb.remove();
          }
          list.appendChild(row);
        });
      }
    }
    renumber();

    if (addBtn) {
      addBtn.addEventListener("click", function () {
        list.appendChild(makeRow("", ""));
        renumber();
      });
    }

    if (classForm) {
      classForm.addEventListener("submit", function () {
        var rows = [];
        list.querySelectorAll(".curriculum-form-item").forEach(function (item) {
          var title = item.querySelector(".curriculum-title-input").value.trim();
          var desc = item.querySelector(".curriculum-desc-input").value.trim();
          if (title || desc) rows.push(title + "::" + desc);
        });
        hiddenField.value = rows.join("||");
      });
    }
  })();

  // 클래스 개설: 기본정보/상세정보 → 운영정보 단계 전환, 모집인원 스테퍼, 준비물/일정 반영
  (function () {
    var basicStep = document.getElementById("classBasicStep");
    var operationStep = document.getElementById("classOperationStep");
    var nextBtn = document.getElementById("classBasicNextBtn");
    var classForm = document.getElementById("classForm");
    var progressFill = document.getElementById("classFormProgressFill");

    if (nextBtn && basicStep && operationStep) {
      nextBtn.addEventListener("click", function () {
        var weeksDisplay = document.getElementById("scheduleWeeksDisplay");
        if (weeksDisplay) {
          var count = document.querySelectorAll("#curriculumFormList .curriculum-form-item").length;
          weeksDisplay.value = count || 1;
        }
        basicStep.style.display = "none";
        operationStep.style.display = "block";
        if (progressFill) progressFill.style.width = "70%";
        window.scrollTo(0, 0);
      });
    }

    // 모집 인원 스테퍼 (표시용 span ↔ 실제 hidden capacity input 동기화)
    var capacityInput = document.getElementById("id_capacity");
    var capacityValueEl = document.getElementById("capacityStepperValue");
    var minusBtn = document.getElementById("capacityMinusBtn");
    var plusBtn = document.getElementById("capacityPlusBtn");
    if (capacityInput && capacityValueEl) {
      // 페이지 로드 시 표시용 span과 실제 hidden input을 한 번 맞춰둔다 (스테퍼를 안 눌러도 값이 비지 않도록)
      capacityInput.value = parseInt(capacityValueEl.textContent, 10) || 1;
    }
    if (capacityInput && capacityValueEl && minusBtn && plusBtn) {
      minusBtn.addEventListener("click", function () {
        var v = Math.max(1, (parseInt(capacityValueEl.textContent, 10) || 1) - 1);
        capacityValueEl.textContent = v;
        capacityInput.value = v;
      });
      plusBtn.addEventListener("click", function () {
        var v = (parseInt(capacityValueEl.textContent, 10) || 0) + 1;
        capacityValueEl.textContent = v;
        capacityInput.value = v;
      });
    }

    // 주소: 직접 입력 가능한 인풋 + 검색 시트에서 고른 장소, 상세주소를 실제 location 필드로 합치기
    var locationHidden = document.getElementById("id_location");
    var locationMainInput = document.getElementById("locationMainInput");
    var locationDetail = document.getElementById("locationDetailInput");
    var locationSearchTrigger = document.getElementById("locationSearchTrigger");
    var addressSheet = document.getElementById("addressSheet");
    var addressSheetScrim = document.getElementById("addressSheetScrim");
    var addressSheetSearchInput = document.getElementById("addressSheetSearchInput");

    if (locationHidden && locationMainInput && locationDetail && locationHidden.value) {
      var locLines = locationHidden.value.split("\n");
      if (locLines[0]) locationMainInput.value = locLines[0];
      locationDetail.value = locLines.slice(1).join(" ") || "";
    }

    function openAddressSheet() {
      if (addressSheet) addressSheet.style.display = "flex";
      if (addressSheetScrim) addressSheetScrim.style.display = "block";
    }
    function closeAddressSheet() {
      if (addressSheet) addressSheet.style.display = "none";
      if (addressSheetScrim) addressSheetScrim.style.display = "none";
    }
    if (locationSearchTrigger) locationSearchTrigger.addEventListener("click", openAddressSheet);
    if (addressSheetScrim) addressSheetScrim.addEventListener("click", closeAddressSheet);

    document.querySelectorAll(".venue-result-item").forEach(function (item) {
      item.addEventListener("click", function () {
        if (locationMainInput) locationMainInput.value = item.dataset.address;
        closeAddressSheet();
      });
    });

    if (addressSheetSearchInput) {
      addressSheetSearchInput.addEventListener("input", function () {
        var q = addressSheetSearchInput.value.trim();
        document.querySelectorAll(".venue-result-item").forEach(function (item) {
          var match = !q || item.dataset.name.indexOf(q) !== -1 || item.dataset.address.indexOf(q) !== -1;
          item.style.display = match ? "block" : "none";
        });
      });
    }

    if (classForm) {
      classForm.addEventListener("submit", function () {
        // 목표/준비물을 커리큘럼 필드의 ###GOAL###/###PREP### 마커로 접어넣기 (별도 모델 필드가 없어 기존 커리큘럼 인코딩 방식 재사용)
        var prepInput = document.getElementById("prepItemsInput");
        var hiddenCurriculum = document.getElementById("id_curriculum");
        if (hiddenCurriculum) {
          var goalText = hiddenCurriculum.dataset.goal || "";
          var prepValue = prepInput ? prepInput.value.trim() : "";
          if (goalText || prepValue) {
            var items = prepValue
              ? prepValue.split(",").map(function (s) {
                  return s.trim();
                }).filter(Boolean).join("||")
              : "";
            hiddenCurriculum.value += "###GOAL###" + goalText + "###PREP###" + items;
          }
        }

        // 주소 두 줄을 합쳐서 실제 location 필드에 반영
        // (location은 <input type="text">라 개행 문자를 넣어도 브라우저가 한 줄로 정리해버려서, 쉼표로 이어붙인다)
        if (locationHidden && locationMainInput) {
          var mainAddr = locationMainInput.value.trim();
          locationHidden.value = locationDetail && locationDetail.value
            ? mainAddr + ", " + locationDetail.value
            : mainAddr;
        }

        // 수업 시작일/시간을 세션에 저장해두고, 미리보기 페이지에서 실제 일정으로 등록
        var titleInput = document.getElementById("id_title");
        var startDateInput = document.getElementById("scheduleStartDate");
        var startTimeInput = document.getElementById("scheduleStartTime");
        var endTimeInput = document.getElementById("scheduleEndTime");
        var capacityEl = document.getElementById("id_capacity");
        var weeksDisplayEl = document.getElementById("scheduleWeeksDisplay");

        if (titleInput && startDateInput && startDateInput.value) {
          var weeks = parseInt((weeksDisplayEl && weeksDisplayEl.value) || "1", 10) || 1;
          var startDate = startDateInput.value;
          var startTime = (startTimeInput && startTimeInput.value) || "20:00";
          var endTime = (endTimeInput && endTimeInput.value) || "21:00";

          var startParts = startDate.split("-").map(Number);
          var endDateObj = new Date(startParts[0], startParts[1] - 1, startParts[2]);
          endDateObj.setDate(endDateObj.getDate() + (weeks - 1) * 7);
          var pad = function (n) {
            return String(n).padStart(2, "0");
          };
          var endDate = endDateObj.getFullYear() + "-" + pad(endDateObj.getMonth() + 1) + "-" + pad(endDateObj.getDate());

          try {
            sessionStorage.setItem(
              "pendingSchedule",
              JSON.stringify({
                classTitle: titleInput.value,
                startTime: startDate + "T" + startTime,
                endTime: endDate + "T" + endTime,
                maxParticipants: (capacityEl && capacityEl.value) || 1,
              })
            );
          } catch (e) {
            /* sessionStorage 사용 불가 시 조용히 무시 */
          }
        }
      });
    }
  })();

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

  // 코치 프로필 전체 보기 버튼 -> 코치 프로필 페이지(오버레이) 열기
  document.querySelectorAll(".coach-profile-link").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var overlay = document.getElementById("coach-profile-overlay");
      if (overlay) overlay.classList.add("is-open");
    });
  });

  // 코치 프로필 페이지 닫기(뒤로가기)
  var coachProfileCloseBtn = document.getElementById("coachProfileCloseBtn");
  if (coachProfileCloseBtn) {
    coachProfileCloseBtn.addEventListener("click", function () {
      var overlay = document.getElementById("coach-profile-overlay");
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
