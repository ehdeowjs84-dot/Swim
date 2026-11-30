import http.cookiejar
import json
import os
import re
import socket
import ssl
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE_URL = "https://www.djsiseol.or.kr"
PORT = int(os.environ.get("PORT", 8080))

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-status-bar-style" content="default" />
  <meta name="apple-mobile-web-app-title" content="한밭수영장" />
  <link rel="manifest" href="/manifest.json" />
  <title>한밭수영장 예매 도우미</title>
  <style>
    :root {
      --bg: #f6f4ec;
      --card: #ffffff;
      --primary: #4f6344;
      --primary-dark: #3d4e34;
      --text: #1f241c;
      --muted: #6c7267;
      --border: #e5e1d3;
      --danger: #b43c3c;
    }
    * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Pretendard", sans-serif;
      background: var(--bg);
      color: var(--text);
      padding-bottom: 40px;
    }
    header {
      background: linear-gradient(180deg, #f3e4a6 0%, #f6f4ec 100%);
      padding: 20px 20px 14px;
      border-bottom: 1px solid var(--border);
    }
    .sub { font-size: 11px; letter-spacing: 1.2px; color: var(--muted); font-weight: 700; }
    h1 { margin: 4px 0 0; font-size: 22px; }
    .container { padding: 16px; max-width: 520px; margin: 0 auto; }
    .summary {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 14px 16px;
      display: flex;
      justify-content: space-around;
      text-align: center;
      margin-bottom: 12px;
    }
    .summary .label { font-size: 12px; color: var(--muted); }
    .summary .val { font-size: 22px; font-weight: 800; margin-top: 3px; }
    .course-box {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 14px 16px;
      margin-bottom: 14px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }
    .course-box .tag { font-size: 11px; color: var(--muted); font-weight: 700; }
    .course-box .cname { font-size: 15px; font-weight: 700; margin-top: 2px; }
    .course-box .ctime { font-size: 12px; color: var(--primary-dark); margin-top: 2px; }
    .actions { display: flex; gap: 8px; margin-bottom: 12px; }
    button {
      border: none;
      border-radius: 12px;
      font-size: 15px;
      font-weight: 700;
      cursor: pointer;
      padding: 12px 14px;
    }
    .btn-primary { background: var(--primary); color: #fff; flex: 1; }
    .btn-primary:active { background: var(--primary-dark); }
    .btn-ghost { background: var(--card); color: var(--text); border: 1px solid var(--border); }
    .btn-sm { padding: 8px 11px; font-size: 13px; border-radius: 10px; }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 14px;
      margin-bottom: 10px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }
    .info { flex: 1; min-width: 0; }
    .title { font-size: 16px; font-weight: 700; }
    .status { font-size: 13px; margin-top: 5px; color: var(--primary-dark); word-break: break-word; }
    .status.err { color: var(--danger); }
    .row-btns { display: flex; align-items: center; gap: 6px; }
    .btn-apply {
      background: var(--primary);
      color: #fff;
      padding: 10px 14px;
      min-width: 64px;
      font-size: 14px;
    }
    .btn-apply.done { background: #8a9484; }
    .btn-apply:disabled { opacity: 0.55; }
    .btn-edit {
      background: #f0eee5;
      color: var(--text);
      padding: 10px 10px;
      font-size: 13px;
    }
    .btn-del {
      background: transparent;
      color: var(--muted);
      padding: 6px 6px;
      font-size: 14px;
    }
    .backup-bar { display: flex; gap: 8px; margin-top: 16px; }
    .hint { font-size: 12px; color: var(--muted); margin-top: 8px; line-height: 1.45; }
    .modal-backdrop {
      position: fixed; inset: 0; background: rgba(0,0,0,0.4);
      display: none; align-items: flex-end; justify-content: center; z-index: 50;
    }
    .modal-backdrop.open { display: flex; }
    .modal {
      background: var(--card);
      width: 100%; max-width: 520px;
      border-radius: 20px 20px 0 0;
      padding: 20px;
      max-height: 90vh;
      overflow-y: auto;
    }
    .field { margin-bottom: 12px; }
    .field label { display: block; font-size: 12px; color: var(--muted); margin-bottom: 4px; font-weight: 600; }
    .field input, .field select, .field textarea {
      width: 100%; padding: 11px 12px; border-radius: 10px;
      border: 1px solid var(--border); font-size: 15px; background: #faf9f5;
      font-family: inherit;
    }
    .course-row { display: flex; gap: 8px; }
    .course-row input { flex: 1; }
    .course-preview { font-size: 12px; color: var(--primary-dark); margin-top: 5px; min-height: 16px; }
  </style>
</head>
<body>
  <header>
    <div class="sub">HANBAT SWIM</div>
    <h1>한밭수영장 예매 도우미</h1>
  </header>

  <div class="container">
    <div class="summary">
      <div>
        <div class="label">등록 계정</div>
        <div class="val" id="countTotal">0 / 10</div>
      </div>
      <div>
        <div class="label">접수 완료</div>
        <div class="val" id="countDone">0 / 10</div>
      </div>
    </div>

    <!-- 공통 신청 강좌 설정 -->
    <div class="course-box">
      <div style="flex:1;min-width:0;">
        <div class="tag">공통 신청 강좌 (전체 계정 동일 적용)</div>
        <div class="cname" id="globalCourseTitle">마스터2_09:10 (코드 00071)</div>
        <div class="ctime" id="globalCourseSub">09:10 ~ 10:00 / 월화목금 · 성인</div>
      </div>
      <button class="btn-edit" id="btnEditCourse">변경</button>
    </div>

    <div class="actions">
      <button class="btn-primary" id="btnOpenAdd">+ 계정 추가 (최대 10개)</button>
      <button class="btn-ghost" id="btnReset">상태 초기화</button>
    </div>

    <div id="list"></div>

    <div class="backup-bar">
      <button class="btn-ghost btn-sm" id="btnExport" style="flex:1;">계정 백업 복사</button>
      <button class="btn-ghost btn-sm" id="btnImport" style="flex:1;">백업 불러오기</button>
    </div>
    <div class="hint">
      * 입력한 아이디·비밀번호·강좌는 이 기기(브라우저) 안에만 저장됩니다.<br>
      * 사파리와 '홈 화면에 추가' 앱은 저장 공간이 따로이므로, 옮기실 때 '계정 백업 복사' 후 '백업 불러오기'를 쓰시면 바로 복사됩니다.
    </div>
  </div>

  <!-- 계정 추가 / 수정 모달 -->
  <div class="modal-backdrop" id="modal">
    <div class="modal">
      <h2 id="modalTitle" style="margin:0 0 14px;font-size:18px;">가족 계정 추가</h2>
      <div class="field">
        <label>별칭 (예: 본인, 엄마)</label>
        <input id="inNick" placeholder="본인" />
      </div>
      <div class="field">
        <label>공단 아이디</label>
        <input id="inId" autocapitalize="none" autocorrect="off" placeholder="아이디" />
      </div>
      <div class="field">
        <label>비밀번호</label>
        <input id="inPw" type="password" placeholder="비밀번호" />
      </div>
      <div class="actions">
        <button class="btn-ghost" id="btnCancel" style="flex:1;">취소</button>
        <button class="btn-primary" id="btnSave" style="flex:1;">저장</button>
      </div>
    </div>
  </div>

  <!-- 공통 강좌 변경 모달 -->
  <div class="modal-backdrop" id="courseModal">
    <div class="modal">
      <h2 style="margin:0 0 14px;font-size:18px;">공통 신청 강좌 변경</h2>
      <div class="field">
        <label>한밭수영장 강좌 선택</label>
        <select id="inPresetCourse">
          <option value="">-- 목록에서 선택 (또는 아래에 코드 직접 입력) --</option>
          <option value="00071">마스터2_09:10 (09:10~10:00 · 월화목금 · 정원 35)</option>
          <option value="00041">마스터1_09:10 (09:10~10:00 · 월화목금)</option>
          <option value="00068">교정2_09:10 (09:10~10:00 · 월화목금)</option>
          <option value="00029">교정1_09:10 (09:10~10:00 · 월화목금)</option>
          <option value="00019">상급_09:10 (09:10~10:00 · 월화목금)</option>
          <option value="00020">중급_09:10 (09:10~10:00 · 월화목금)</option>
          <option value="00009">초급_09:10 (09:10~10:00 · 월화목금)</option>
          <option value="00072">마스터2_10:10 (10:10~11:00 · 월화목금)</option>
          <option value="00040">마스터1_10:10 (10:10~11:00 · 월화목금)</option>
          <option value="00008">초급_06:10 (06:10~07:00 · 월화목금)</option>
          <option value="00006">마스터2_06:10 (06:10~07:00 · 월화목금)</option>
          <option value="00035">마스터2_07:10 (07:10~08:00 · 월화목금)</option>
        </select>
      </div>
      <div class="field">
        <label>강좌 코드 (직접 입력 가능)</label>
        <div class="course-row">
          <input id="inGlobalClass" value="00071" placeholder="00071" />
          <button type="button" class="btn-ghost btn-sm" id="btnLookup">강좌 확인</button>
        </div>
        <div class="course-preview" id="coursePreview"></div>
      </div>
      <div class="field">
        <label>대상</label>
        <select id="inGlobalItem">
          <option value="I000001">성인 (I000001)</option>
          <option value="I000002">청소년 (I000002)</option>
        </select>
      </div>
      <div class="actions">
        <button class="btn-ghost" id="btnCourseCancel" style="flex:1;">취소</button>
        <button class="btn-primary" id="btnCourseSave" style="flex:1;">적용</button>
      </div>
    </div>
  </div>

  <!-- 백업 불러오기 모달 -->
  <div class="modal-backdrop" id="importModal">
    <div class="modal">
      <h2 style="margin:0 0 10px;font-size:18px;">백업 데이터 불러오기</h2>
      <div class="field">
        <label>'계정 백업 복사'로 복사한 텍스트를 붙여넣어 주세요.</label>
        <textarea id="inImport" rows="5" placeholder='[{"nick":"본인",...}]'></textarea>
      </div>
      <div class="actions">
        <button class="btn-ghost" id="btnImportCancel" style="flex:1;">취소</button>
        <button class="btn-primary" id="btnImportSave" style="flex:1;">불러오기</button>
      </div>
    </div>
  </div>

  <script>
    const STORAGE_KEY = "hanbat_accounts_v1";
    const COURSE_KEY = "hanbat_global_course_v1";
    const MAX = 10;
    let busy = false;
    let editIndex = -1;

    function loadAccounts() {
      try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]"); }
      catch { return []; }
    }
    function saveAccounts(arr) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(arr));
      render();
    }

    function loadCourse() {
      try {
        const saved = JSON.parse(localStorage.getItem(COURSE_KEY) || "null");
        if (saved && saved.classcd) return saved;
      } catch {}
      return {
        classcd: "00071",
        itemcd: "I000001",
        name: "마스터2_09:10",
        time: "09:10 ~ 10:00 / 월화목금"
      };
    }
    function saveCourse(c) {
      localStorage.setItem(COURSE_KEY, JSON.stringify(c));
      render();
    }

    function render() {
      const course = loadCourse();
      document.getElementById("globalCourseTitle").textContent =
        `${course.name || "강좌"} (코드 ${course.classcd})`;
      const itemLabel = course.itemcd === "I000002" ? "청소년" : "성인";
      document.getElementById("globalCourseSub").textContent =
        `${course.time ? course.time + " · " : ""}${itemLabel}`;

      const arr = loadAccounts();
      const done = arr.filter(a => a.done).length;
      document.getElementById("countTotal").textContent = `${arr.length} / ${MAX}`;
      document.getElementById("countDone").textContent = `${done} / ${arr.length || MAX}`;
      document.getElementById("btnOpenAdd").disabled = arr.length >= MAX;

      const list = document.getElementById("list");
      list.innerHTML = "";
      if (arr.length === 0) {
        list.innerHTML = `<div class="card"><div class="info"><div class="status" style="color:var(--muted);margin:0;">위 "+ 계정 추가" 버튼을 눌러 가족 계정을 저장해 주세요.</div></div></div>`;
        return;
      }

      arr.forEach((acc, idx) => {
        const card = document.createElement("div");
        card.className = "card";
        card.innerHTML = `
          <div class="info">
            <div class="title">${idx + 1}. ${escapeHtml(acc.nick)} (${escapeHtml(acc.id)})</div>
            <div class="status ${acc.err ? "err" : ""}">${escapeHtml(acc.status || "대기 중")}</div>
          </div>
          <div class="row-btns">
            <button class="btn-edit" ${busy ? "disabled" : ""}>수정</button>
            <button class="btn-apply ${acc.done ? "done" : ""}" ${busy ? "disabled" : ""}>${acc.done ? "완료" : "접수"}</button>
            <button class="btn-del" title="삭제">✕</button>
          </div>
        `;
        card.querySelector(".btn-edit").onclick = () => openEditModal(idx);
        card.querySelector(".btn-apply").onclick = () => runApply(idx);
        card.querySelector(".btn-del").onclick = () => {
          if (!confirm(`${acc.nick} (${acc.id}) 계정을 삭제할까요?`)) return;
          const next = loadAccounts();
          next.splice(idx, 1);
          saveAccounts(next);
        };
        list.appendChild(card);
      });
    }

    function openAddModal() {
      editIndex = -1;
      document.getElementById("modalTitle").textContent = "가족 계정 추가";
      document.getElementById("inNick").value = "";
      document.getElementById("inId").value = "";
      document.getElementById("inPw").value = "";
      document.getElementById("modal").classList.add("open");
    }

    function openEditModal(idx) {
      const acc = loadAccounts()[idx];
      if (!acc) return;
      editIndex = idx;
      document.getElementById("modalTitle").textContent = "계정 정보 수정";
      document.getElementById("inNick").value = acc.nick || "";
      document.getElementById("inId").value = acc.id || "";
      document.getElementById("inPw").value = acc.pw || "";
      document.getElementById("modal").classList.add("open");
    }

    async function lookupCourse(code) {
      const preview = document.getElementById("coursePreview");
      preview.textContent = "강좌 정보 조회 중...";
      try {
        const res = await fetch(`/api/course?classcd=${encodeURIComponent(code)}`);
        const data = await res.json();
        if (data.ok) {
          preview.textContent = `${data.name} (${data.time})`;
          return data;
        } else {
          preview.textContent = data.message || "강좌 정보를 찾지 못했습니다.";
          return null;
        }
      } catch (e) {
        preview.textContent = "조회 오류: " + e.message;
        return null;
      }
    }

    async function runApply(idx) {
      if (busy) return;
      busy = true;
      const arr = loadAccounts();
      const acc = arr[idx];
      const course = loadCourse();
      arr[idx].status = "로그인 및 접수 중...";
      arr[idx].err = false;
      saveAccounts(arr);

      try {
        const res = await fetch("/api/register", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            user_id: acc.id,
            user_password: acc.pw,
            classcd: course.classcd,
            itemcd: course.itemcd
          })
        });
        const data = await res.json();
        const latest = loadAccounts();
        latest[idx].done = !!data.ok;
        latest[idx].err = !data.ok;
        latest[idx].status = data.message || (data.ok ? "접수 완료" : "실패");
        saveAccounts(latest);
      } catch (e) {
        const latest = loadAccounts();
        latest[idx].done = false;
        latest[idx].err = true;
        latest[idx].status = "서버 연결 오류: " + e.message;
        saveAccounts(latest);
      } finally {
        busy = false;
        render();
      }
    }

    function escapeHtml(s) {
      return String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
    }

    document.getElementById("btnOpenAdd").onclick = openAddModal;
    document.getElementById("btnCancel").onclick = () => document.getElementById("modal").classList.remove("open");
    document.getElementById("btnReset").onclick = () => {
      const arr = loadAccounts().map(a => ({ ...a, done: false, err: false, status: "대기 중" }));
      saveAccounts(arr);
    };
    document.getElementById("btnSave").onclick = () => {
      const nick = document.getElementById("inNick").value.trim();
      const id = document.getElementById("inId").value.trim();
      const pw = document.getElementById("inPw").value;
      if (!id || !pw) return alert("아이디와 비밀번호를 입력해 주세요.");

      const arr = loadAccounts();
      if (editIndex >= 0 && arr[editIndex]) {
        arr[editIndex] = { ...arr[editIndex], nick: nick || id, id, pw };
      } else {
        if (arr.length >= MAX) return alert("최대 10개까지만 저장할 수 있습니다.");
        arr.push({ nick: nick || id, id, pw, done: false, err: false, status: "대기 중" });
      }
      saveAccounts(arr);
      document.getElementById("modal").classList.remove("open");
    };

    // 공통 강좌 변경 모달
    document.getElementById("btnEditCourse").onclick = () => {
      const c = loadCourse();
      document.getElementById("inGlobalClass").value = c.classcd || "00071";
      document.getElementById("inPresetCourse").value = c.classcd || "";
      document.getElementById("inGlobalItem").value = c.itemcd || "I000001";
      document.getElementById("coursePreview").textContent = c.name ? `${c.name} (${c.time})` : "";
      document.getElementById("courseModal").classList.add("open");
    };
    document.getElementById("inPresetCourse").onchange = (e) => {
      const val = e.target.value;
      if (val) {
        document.getElementById("inGlobalClass").value = val;
        lookupCourse(val);
      }
    };
    document.getElementById("btnCourseCancel").onclick = () => {
      document.getElementById("courseModal").classList.remove("open");
    };
    document.getElementById("btnLookup").onclick = () => {
      const code = document.getElementById("inGlobalClass").value.trim();
      if (code) lookupCourse(code);
    };
    document.getElementById("btnCourseSave").onclick = async () => {
      const classcd = document.getElementById("inGlobalClass").value.trim() || "00071";
      const itemcd = document.getElementById("inGlobalItem").value;
      const info = await lookupCourse(classcd);
      saveCourse({
        classcd,
        itemcd,
        name: info ? info.name : `강좌 ${classcd}`,
        time: info ? info.time : ""
      });
      document.getElementById("courseModal").classList.remove("open");
    };

    // 백업 복사 / 불러오기
    document.getElementById("btnExport").onclick = async () => {
      const raw = localStorage.getItem(STORAGE_KEY) || "[]";
      try {
        await navigator.clipboard.writeText(raw);
        alert("저장된 계정 백업 텍스트를 복사했어요! 다른 브라우저의 '백업 불러오기'에 붙여넣으세요.");
      } catch {
        prompt("아래 텍스트를 전체 복사하세요:", raw);
      }
    };
    document.getElementById("btnImport").onclick = () => {
      document.getElementById("inImport").value = "";
      document.getElementById("importModal").classList.add("open");
    };
    document.getElementById("btnImportCancel").onclick = () => {
      document.getElementById("importModal").classList.remove("open");
    };
    document.getElementById("btnImportSave").onclick = () => {
      try {
        const parsed = JSON.parse(document.getElementById("inImport").value.trim());
        if (!Array.isArray(parsed)) throw new Error("형식이 올바르지 않습니다.");
        saveAccounts(parsed.slice(0, MAX));
        document.getElementById("importModal").classList.remove("open");
        alert(`${Math.min(parsed.length, MAX)}개 계정을 불러왔습니다.`);
      } catch (e) {
        alert("불러오기 실패: " + e.message);
      }
    };

    render();
  </script>
</body>
</html>
"""


def make_opener():
    cj = http.cookiejar.CookieJar()
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(cj),
        urllib.request.HTTPSHandler(context=ctx),
    )
    opener.addheaders = [
        ("User-Agent", "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15")
    ]
    return opener


def extract_input_value(name: str, html: str) -> str | None:
    patterns = [
        rf'name=["\']{re.escape(name)}["\'][^>]*value=["\']([^"\']*)["\']',
        rf'value=["\']([^"\']*)["\'][^>]*name=["\']{re.escape(name)}["\']',
    ]
    for pattern in patterns:
        m = re.search(pattern, html, re.IGNORECASE)
        if m:
            return m.group(1)
    return None


def fetch_course_info(classcd: str) -> dict:
    opener = make_opener()
    try:
        url = f"{BASE_URL}/res/www/36?action=read&comcd=DJSISEOL07&classcd={urllib.parse.quote(classcd)}&type=R"
        with opener.open(url, timeout=10) as resp:
            html = resp.read().decode("utf-8", errors="replace")
        name_m = re.search(r"강좌명</th>\s*<td[^>]*>(.*?)</td>", html, re.S)
        time_m = re.search(r"시간/요일</th>\s*<td[^>]*>(.*?)</td>", html, re.S)
        if not name_m:
            return {"ok": False, "message": "해당 강좌 코드를 찾지 못했습니다."}
        name = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", name_m.group(1))).strip()
        time_str = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", time_m.group(1))).strip() if time_m else ""
        return {"ok": True, "name": name, "time": time_str}
    except Exception as e:
        return {"ok": False, "message": f"조회 오류: {e}"}


def register_one_account(user_id: str, user_password: str, classcd: str, itemcd: str) -> dict:
    opener = make_opener()
    try:
        with opener.open(f"{BASE_URL}/res/www/53", timeout=15) as resp:
            login_html = resp.read().decode("utf-8", errors="replace")

        token = extract_input_value("SecurityToken", login_html)
        if not token:
            return {"ok": False, "message": "로그인 보안 토큰을 찾지 못했습니다."}

        login_data = urllib.parse.urlencode({
            "SecurityToken": token,
            "user_id": user_id,
            "user_password": user_password,
        }).encode("utf-8")
        req = urllib.request.Request(f"{BASE_URL}/res/www/53", data=login_data, method="POST")
        with opener.open(req, timeout=15) as resp:
            after_login_html = resp.read().decode("utf-8", errors="replace")

        if "multiloginok" in after_login_html or "이미 로그인된 다른 기기가 있습니다" in after_login_html:
            with opener.open(f"{BASE_URL}/res/www/53?action=multiloginok", timeout=15) as resp:
                after_login_html = resp.read().decode("utf-8", errors="replace")

        if "/res/www/52" not in after_login_html:
            return {"ok": False, "message": "로그인 실패 (아이디/비밀번호를 확인해 주세요)"}

        comcd = "DJSISEOL07"
        type_code = "R"
        read_url = f"{BASE_URL}/res/www/36?action=read&comcd={comcd}&classcd={classcd}&type={type_code}"
        with opener.open(read_url, timeout=15) as resp:
            detail_html = resp.read().decode("utf-8", errors="replace")

        course_token = extract_input_value("SecurityToken", detail_html)
        memno = extract_input_value("memno", detail_html)
        if not course_token:
            return {"ok": False, "message": "강좌 페이지 보안 토큰을 찾지 못했습니다."}
        if not memno:
            return {"ok": False, "message": "실수강자 번호(memno)를 찾지 못했습니다. 신청 기간/대상을 확인해 주세요."}

        apply_data = urllib.parse.urlencode({
            "url": f"?comcd={comcd}&classcd={classcd}&action=read&type={type_code}",
            "comcd": comcd,
            "classcd": classcd,
            "type": type_code,
            "class_no": extract_input_value("class_no", detail_html) or "",
            "sale_no": extract_input_value("sale_no", detail_html) or "",
            "SecurityToken": course_token,
            "status": extract_input_value("status", detail_html) or type_code,
            "itemcd": itemcd,
            "month": "1",
            "memno": memno,
        }).encode("utf-8")
        apply_req = urllib.request.Request(f"{BASE_URL}/res/www/36?action=write", data=apply_data, method="POST")
        with opener.open(apply_req, timeout=15) as resp:
            result_html = resp.read().decode("utf-8", errors="replace")

        m = re.search(r"alert\(['\"]([^'\"]+)['\"]\)", result_html)
        msg = m.group(1) if m else "접수 요청이 전송되었습니다. (마이페이지에서 확인해 주세요)"
        return {"ok": True, "message": msg}

    except Exception as e:
        return {"ok": False, "message": f"오류: {e}"}

    finally:
        try:
            with opener.open(f"{BASE_URL}/res/www/52", timeout=10):
                pass
        except Exception:
            pass


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/":
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif parsed.path == "/manifest.json":
            manifest = {
                "name": "한밭수영장 예매 도우미",
                "short_name": "한밭수영장",
                "start_url": "/",
                "display": "standalone",
                "background_color": "#f6f4ec",
                "theme_color": "#4f6344",
            }
            body = json.dumps(manifest, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/manifest+json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif parsed.path == "/api/course":
            qs = urllib.parse.parse_qs(parsed.query)
            code = qs.get("classcd", [""])[0].strip()
            result = fetch_course_info(code) if code else {"ok": False, "message": "강좌 코드를 입력해 주세요."}
            body = json.dumps(result, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == "/api/register":
            length = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(length)
            try:
                payload = json.loads(raw.decode("utf-8"))
                result = register_one_account(
                    user_id=payload.get("user_id", ""),
                    user_password=payload.get("user_password", ""),
                    classcd=payload.get("classcd", "00071"),
                    itemcd=payload.get("itemcd", "I000001"),
                )
            except Exception as e:
                result = {"ok": False, "message": str(e)}

            body = json.dumps(result, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass


def get_local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


if __name__ == "__main__":
    ip = get_local_ip()
    print("==========================================")
    print(" 한밭수영장 예매 도우미 서버가 시작되었습니다!")
    print(f" 아이폰 사파리에서 아래 주소로 접속하세요:")
    print(f" http://{ip}:{PORT}")
    print("==========================================")
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    server.serve_forever()
