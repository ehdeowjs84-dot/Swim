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
      --accent: #e9d999;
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
      padding: 16px;
      display: flex;
      justify-content: space-around;
      text-align: center;
      margin-bottom: 16px;
    }
    .summary .label { font-size: 12px; color: var(--muted); }
    .summary .val { font-size: 24px; font-weight: 800; margin-top: 4px; }
    .actions { display: flex; gap: 8px; margin-bottom: 14px; }
    button {
      border: none;
      border-radius: 12px;
      font-size: 15px;
      font-weight: 700;
      cursor: pointer;
      padding: 12px 16px;
    }
    .btn-primary { background: var(--primary); color: #fff; flex: 1; }
    .btn-primary:active { background: var(--primary-dark); }
    .btn-ghost { background: var(--card); color: var(--text); border: 1px solid var(--border); }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 14px;
      margin-bottom: 10px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }
    .info { flex: 1; min-width: 0; }
    .title { font-size: 16px; font-weight: 700; }
    .meta { font-size: 12px; color: var(--muted); margin-top: 2px; }
    .status { font-size: 13px; margin-top: 6px; color: var(--primary-dark); word-break: break-word; }
    .status.err { color: var(--danger); }
    .btn-apply {
      background: var(--primary);
      color: #fff;
      padding: 10px 14px;
      min-width: 72px;
      font-size: 14px;
    }
    .btn-apply.done { background: #8a9484; }
    .btn-apply:disabled { opacity: 0.55; }
    .btn-del {
      background: transparent;
      color: var(--muted);
      padding: 6px 8px;
      font-size: 13px;
    }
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
    }
    .field { margin-bottom: 12px; }
    .field label { display: block; font-size: 12px; color: var(--muted); margin-bottom: 4px; font-weight: 600; }
    .field input, .field select {
      width: 100%; padding: 11px 12px; border-radius: 10px;
      border: 1px solid var(--border); font-size: 15px; background: #faf9f5;
    }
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

    <div class="actions">
      <button class="btn-primary" id="btnOpenAdd">+ 계정 추가 (최대 10개)</button>
      <button class="btn-ghost" id="btnReset">상태 초기화</button>
    </div>

    <div id="list"></div>
  </div>

  <div class="modal-backdrop" id="modal">
    <div class="modal">
      <h2 style="margin:0 0 14px;font-size:18px;">가족 계정 추가</h2>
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
      <div class="field">
        <label>강좌 코드 (예: 초급 06:10 = 00008)</label>
        <input id="inClass" value="00008" />
      </div>
      <div class="field">
        <label>대상</label>
        <select id="inItem">
          <option value="I000001">성인 (I000001)</option>
          <option value="I000002">청소년 (I000002)</option>
        </select>
      </div>
      <div class="actions">
        <button class="btn-ghost" id="btnCancel" style="flex:1;">취소</button>
        <button class="btn-primary" id="btnSave" style="flex:1;">저장</button>
      </div>
    </div>
  </div>

  <script>
    const STORAGE_KEY = "hanbat_accounts_v1";
    const MAX = 10;
    let busy = false;

    function load() {
      try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]"); }
      catch { return []; }
    }
    function save(arr) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(arr));
      render();
    }

    function render() {
      const arr = load();
      const done = arr.filter(a => a.done).length;
      document.getElementById("countTotal").textContent = `${arr.length} / ${MAX}`;
      document.getElementById("countDone").textContent = `${done} / ${arr.length || MAX}`;
      document.getElementById("btnOpenAdd").disabled = arr.length >= MAX;

      const list = document.getElementById("list");
      list.innerHTML = "";
      if (arr.length === 0) {
        list.innerHTML = `<div class="card"><div class="info"><div class="meta">위 "+ 계정 추가" 버튼을 눌러 가족 계정을 저장해 주세요.</div></div></div>`;
        return;
      }

      arr.forEach((acc, idx) => {
        const card = document.createElement("div");
        card.className = "card";
        card.innerHTML = `
          <div class="info">
            <div class="title">${idx + 1}. ${escapeHtml(acc.nick)} (${escapeHtml(acc.id)})</div>
            <div class="meta">강좌: ${escapeHtml(acc.classcd)} · ${acc.itemcd === "I000002" ? "청소년" : "성인"}</div>
            <div class="status ${acc.err ? "err" : ""}">${escapeHtml(acc.status || "대기 중")}</div>
          </div>
          <button class="btn-apply ${acc.done ? "done" : ""}" ${busy ? "disabled" : ""}>${acc.done ? "완료" : "접수"}</button>
          <button class="btn-del" title="삭제">✕</button>
        `;
        card.querySelector(".btn-apply").onclick = () => runApply(idx);
        card.querySelector(".btn-del").onclick = () => {
          const next = load();
          next.splice(idx, 1);
          save(next);
        };
        list.appendChild(card);
      });
    }

    async function runApply(idx) {
      if (busy) return;
      busy = true;
      const arr = load();
      const acc = arr[idx];
      arr[idx].status = "로그인 및 접수 중...";
      arr[idx].err = false;
      save(arr);

      try {
        const res = await fetch("/api/register", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            user_id: acc.id,
            user_password: acc.pw,
            classcd: acc.classcd,
            itemcd: acc.itemcd
          })
        });
        const data = await res.json();
        const latest = load();
        latest[idx].done = !!data.ok;
        latest[idx].err = !data.ok;
        latest[idx].status = data.message || (data.ok ? "접수 완료" : "실패");
        save(latest);
      } catch (e) {
        const latest = load();
        latest[idx].done = false;
        latest[idx].err = true;
        latest[idx].status = "서버 연결 오류: " + e.message;
        save(latest);
      } finally {
        busy = false;
        render();
      }
    }

    function escapeHtml(s) {
      return String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
    }

    document.getElementById("btnOpenAdd").onclick = () => document.getElementById("modal").classList.add("open");
    document.getElementById("btnCancel").onclick = () => document.getElementById("modal").classList.remove("open");
    document.getElementById("btnReset").onclick = () => {
      const arr = load().map(a => ({ ...a, done: false, err: false, status: "대기 중" }));
      save(arr);
    };
    document.getElementById("btnSave").onclick = () => {
      const nick = document.getElementById("inNick").value.trim();
      const id = document.getElementById("inId").value.trim();
      const pw = document.getElementById("inPw").value;
      const classcd = document.getElementById("inClass").value.trim() || "00008";
      const itemcd = document.getElementById("inItem").value;
      if (!id || !pw) return alert("아이디와 비밀번호를 입력해 주세요.");

      const arr = load();
      if (arr.length >= MAX) return alert("최대 10개까지만 저장할 수 있습니다.");
      arr.push({ nick: nick || id, id, pw, classcd, itemcd, done: false, err: false, status: "대기 중" });
      save(arr);

      document.getElementById("inNick").value = "";
      document.getElementById("inId").value = "";
      document.getElementById("inPw").value = "";
      document.getElementById("modal").classList.remove("open");
    };

    render();
  </script>
</body>
</html>
"""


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


def register_one_account(user_id: str, user_password: str, classcd: str, itemcd: str) -> dict:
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

    try:
        # 1. 로그인 페이지에서 SecurityToken 획득
        with opener.open(f"{BASE_URL}/res/www/53", timeout=15) as resp:
            login_html = resp.read().decode("utf-8", errors="replace")

        token = extract_input_value("SecurityToken", login_html)
        if not token:
            return {"ok": False, "message": "로그인 보안 토큰을 찾지 못했습니다."}

        # 2. 로그인 요청
        login_data = urllib.parse.urlencode({
            "SecurityToken": token,
            "user_id": user_id,
            "user_password": user_password,
        }).encode("utf-8")
        req = urllib.request.Request(f"{BASE_URL}/res/www/53", data=login_data, method="POST")
        with opener.open(req, timeout=15) as resp:
            after_login_html = resp.read().decode("utf-8", errors="replace")

        if "/res/www/52" not in after_login_html and "로그아웃" not in after_login_html:
            return {"ok": False, "message": "로그인 실패 (아이디/비밀번호를 확인해 주세요)"}

        # 3. 강좌 상세 페이지에서 SecurityToken 및 실수강자 memno 추출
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

        # 4. 수강신청 POST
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
        # 5. 로그아웃
        try:
            with opener.open(f"{BASE_URL}/res/www/52", timeout=10):
                pass
        except Exception:
            pass


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/manifest.json":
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
                    classcd=payload.get("classcd", "00008"),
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
