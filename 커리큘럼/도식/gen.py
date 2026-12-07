"""커리큘럼 도식 생성기.

  python gen.py         SVG 생성 (이 폴더에 저장, 커밋 대상)
  python gen.py --png   SVG + Notion 업로드용 2x PNG 생성 (png/, 커밋하지 않음)
"""
import os, sys, html, shutil, subprocess

OUT = os.path.dirname(os.path.abspath(__file__))
FONT = "Pretendard, 'Apple SD Gothic Neo', 'Malgun Gothic', 'Noto Sans KR', sans-serif"
INK = "#1f2937"
MUTED = "#6b7280"
LINE = "#9ca3af"
BG = "#ffffff"
SAVED = []
C = {  # fill, stroke
    "blue": ("#e8f0fe", "#3b6fd8"),
    "green": ("#e6f4ea", "#2f8a4c"),
    "amber": ("#fdf3e1", "#c98a12"),
    "rose": ("#fce8ec", "#c2405e"),
    "violet": ("#efe9fb", "#6d4bc4"),
    "gray": ("#f3f4f6", "#9ca3af"),
}


def esc(s):
    return html.escape(s, quote=True)


class Svg:
    def __init__(self, w, h):
        self.w, self.h, self.parts = w, h, []

    def add(self, s):
        self.parts.append(s)

    def rect(self, x, y, w, h, color="blue", r=12, dash=False, fill=None, sw=2):
        f, s = C[color]
        d = ' stroke-dasharray="6 5"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill or f}" stroke="{s}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, s, size=18, weight=500, color=INK, anchor="middle", halo=False):
        lines = s.split("\n")
        lh = size * 1.35
        y0 = y - (len(lines) - 1) * lh / 2
        for i, ln in enumerate(lines):
            self.add(f'<text x="{x}" y="{y0 + i * lh:.1f}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}" dominant-baseline="central"{' stroke="#ffffff" stroke-width="6" paint-order="stroke" stroke-linejoin="round"' if halo else ''}>{esc(ln)}</text>')

    def box(self, x, y, w, h, label, color="blue", size=18, weight=600, sub=None, dash=False):
        self.rect(x, y, w, h, color, dash=dash)
        if sub:
            self.text(x + w / 2, y + h / 2 - 12, label, size, weight)
            self.text(x + w / 2, y + h / 2 + 14, sub, size - 4, 400, MUTED)
        else:
            self.text(x + w / 2, y + h / 2, label, size, weight)

    def arrow(self, x1, y1, x2, y2, color=LINE, dash=False, curve=None, label=None, lsize=14, loff=(0, -14), lanchor="middle"):
        d = ' stroke-dasharray="6 5"' if dash else ""
        if curve:
            cx, cy = curve
            path = f"M{x1},{y1} Q{cx},{cy} {x2},{y2}"
        else:
            path = f"M{x1},{y1} L{x2},{y2}"
        self.add(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2.2" marker-end="url(#ah)"{d}/>')
        if label:
            lx, ly = ((x1 + x2) / 2, (y1 + y2) / 2) if not curve else (cx, cy)
            self.text(lx + loff[0], ly + loff[1], label, lsize, 500, MUTED, lanchor, halo=True)

    def save(self, name):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" font-family="{esc(FONT)}">'
                f'<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                f'<path d="M0,0 L10,5 L0,10 z" fill="{LINE}"/></marker></defs>'
                f'<rect width="100%" height="100%" fill="{BG}"/>')
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(head + "".join(self.parts) + "</svg>")
        SAVED.append((name, self.w, self.h))


# 0. 단원 층 구조 ----------------------------------------------------------
s = Svg(960, 390)
s.text(480, 36, "아래 층을 이해한 위에 다음 층을 쌓는다", 20, 700)
layers = [("4. 평가 주도 개발", "결과를 평가하고 작업 방식을 개선한다", "rose"),
          ("3. 에이전틱 시스템", "모델·도구·데이터·실행 환경을 연결한다", "violet"),
          ("2. 데이터에 근거해 일하게 하기", "업무 자료를 찾고 공급한다", "green"),
          ("1. LLM Foundation", "입력 맥락·모델·지식 범위를 이해한다", "blue")]
for i, (t, sub, col) in enumerate(layers):
    w = 560 + i * 80
    x = 480 - w / 2
    y = 70 + i * 78
    s.rect(x, y, w, 64, col)
    s.text(480, y + 22, t, 19, 700)
    s.text(480, y + 46, sub, 15, 400, MUTED)
s.save("00_layers.svg")

# 서론. 일이 되게 하는 루프 -------------------------------------------------
s = Svg(960, 470)
s.text(480, 34, "일이 되게 하는 루프", 20, 700)
cx, cy = 480, 250
nodes = [(480, 110, "결과와 기준 정하기", "무엇이 되면 끝인가", "blue"),
         (720, 250, "에이전트가 실행", "자료와 도구를 써서", "violet"),
         (480, 390, "결과 확인", "기준에 맞는가", "green"),
         (240, 250, "고치기", "지시·자료·흐름 수정", "amber")]
bw, bh = 210, 70
for x, y, t, sub, col in nodes:
    s.box(x - bw / 2, y - bh / 2, bw, bh, t, col, 18, 700, sub)
s.arrow(585, 120, 690, 210, curve=(680, 130))
s.arrow(700, 290, 585, 385, curve=(690, 380))
s.arrow(375, 385, 260, 290, curve=(270, 380))
s.arrow(270, 210, 375, 120, curve=(280, 130))
s.rect(390, 220, 180, 60, "gray", dash=True)
s.text(480, 240, "사람", 17, 700)
s.text(480, 262, "루프를 설계하고 개입", 13, 400, MUTED)
s.save("intro_loop.svg")

# 1단원. 컨텍스트 윈도우 구성 ----------------------------------------------
s = Svg(960, 330)
s.text(480, 34, "컨텍스트 윈도우 — 한 번의 응답 생성에서 다룰 수 있는 범위", 20, 700)
segs = [("지시", 120, "blue"), ("대화 이력", 220, "violet"), ("자료", 170, "green"),
        ("도구 실행 결과", 190, "amber"), ("출력 공간", 140, "gray")]
x = 70
for t, w, col in segs:
    s.rect(x, 80, w, 80, col, r=6, dash=(t == "출력 공간"))
    s.text(x + w / 2, 120, t, 17, 700)
    x += w + 4
s.add(f'<path d="M70,180 L906,180" stroke="{INK}" stroke-width="1.5"/>')
s.add(f'<path d="M70,172 L70,188 M906,172 M906,172 L906,188" stroke="{INK}" stroke-width="1.5"/>')
s.text(488, 200, "윈도우 크기는 한정되어 있다", 14, 500, MUTED)
s.rect(70, 230, 400, 74, "rose")
s.text(270, 252, "Context Pollution — 오염", 16, 700)
s.text(270, 280, "관련 없는 내용·오래된 정보·상충하는 지시", 14, 400, MUTED)
s.rect(506, 230, 400, 74, "rose")
s.text(706, 252, "Context Rot — 긴 맥락의 성능 저하", 16, 700)
s.text(706, 280, "길어질수록 필요한 정보를 덜 정확히 쓴다", 14, 400, MUTED)
s.save("u1_context_window.svg")

# 1단원. 모델 선택 vs 추론 수준 --------------------------------------------
s = Svg(960, 300)
s.text(480, 34, "두 가지 선택은 다르다", 20, 700)
s.rect(60, 70, 400, 200, "blue")
s.text(260, 100, "모델 선택", 19, 700)
for i, m in enumerate(["모델 A", "모델 B", "모델 C"]):
    s.rect(95 + i * 115, 135, 100, 50, "gray", r=8, fill="#ffffff")
    s.text(145 + i * 115, 160, m, 15, 600)
s.text(260, 225, "다른 모델로 바꾼다\n수행 특성 · 속도 · 비용", 14, 400, MUTED)
s.rect(500, 70, 400, 200, "violet")
s.text(700, 100, "추론 수준 선택", 19, 700)
labels = ["낮음", "중간", "높음"]
s.add('<path d="M560,160 L840,160" stroke="#6d4bc4" stroke-width="3"/>')
for i, l in enumerate(labels):
    px = 560 + i * 140
    s.add(f'<circle cx="{px}" cy="160" r="{9 + i * 3}" fill="#ffffff" stroke="#6d4bc4" stroke-width="3"/>')
    s.text(px, 192, l, 14, 600)
s.text(700, 235, "같은 모델의 추론 노력을 조절한다\n(지원하는 모델에 한해)", 14, 400, MUTED)
s.save("u1_model_vs_reasoning.svg")

# 1단원. 지식 컷오프 --------------------------------------------------------
s = Svg(960, 300)
s.text(480, 34, "지식 컷오프 — 모델의 학습 지식에는 기준 시점이 있다", 20, 700)
s.rect(60, 90, 520, 70, "blue", r=8)
s.text(320, 125, "학습 지식", 18, 700)
s.rect(580, 90, 320, 70, "gray", r=8, dash=True)
s.text(740, 125, "모델이 모르는 영역", 18, 700, MUTED)
s.add(f'<path d="M580,72 L580,178" stroke="{C["rose"][1]}" stroke-width="3"/>')
s.text(580, 60, "지식 컷오프", 15, 700, C["rose"][1])
s.text(100, 180, "← 과거", 14, 500, MUTED)
s.text(860, 180, "현재 →", 14, 500, MUTED)
s.rect(580, 220, 320, 54, "green", r=8)
s.text(740, 247, "최신 정보·사내 정보 → 자료 제공·검색·조회", 14, 600)
s.save("u1_knowledge_cutoff.svg")

# 2단원. 직접 넣기 vs 찾게 하기 --------------------------------------------
s = Svg(960, 380)
s.text(480, 34, "Context 제공 방식", 20, 700)
# left
s.rect(40, 64, 420, 296, "gray", fill="#fafafa")
s.text(250, 92, "직접 넣기 — 브라우저", 18, 700)
s.box(70, 125, 100, 56, "사람", "amber", 16)
s.box(310, 125, 120, 56, "에이전트", "violet", 16)
s.arrow(172, 153, 308, 153, label="골라서 붙여 넣기", lsize=13)
for i in range(3):
    s.rect(80 + i * 40, 215, 32, 40, "gray", r=4, fill="#ffffff")
s.text(135, 275, "내 파일", 13, 500, MUTED)
s.arrow(135, 213, 135, 183, dash=True)
s.text(250, 320, "무엇이 필요한지 사람이 먼저 알아야 한다", 14, 500, MUTED)
# right
s.rect(500, 64, 420, 296, "gray", fill="#fafafa")
s.text(710, 92, "찾게 하기 — 데스크탑 에이전트", 18, 700)
s.box(530, 125, 100, 56, "사람", "amber", 16)
s.box(770, 125, 120, 56, "에이전트", "violet", 16)
s.arrow(632, 153, 768, 153, label="목표 전달", lsize=13)
for i in range(5):
    s.rect(700 + i * 40, 230, 32, 40, "green", r=4, fill="#ffffff")
s.text(800, 290, "접근할 수 있는 곳의 자료 (SOT)", 13, 500, MUTED)
s.arrow(830, 183, 800, 226, label="직접 찾아 읽기", lsize=13, loff=(14, 0), lanchor="start")
s.text(710, 330, "찾아 읽은 내용도 입력 맥락에 포함된다", 14, 500, MUTED)
s.save("u2_provide_vs_find.svg")

# 2단원. 같은 메모를 Markdown과 HTML로 --------------------------------------
MONO = "Consolas, D2Coding, 'Malgun Gothic', monospace"


def rich(s, x, y, segs, size=15, font=None):
    """segs: [(text, weight, color)] 를 한 줄로 이어 쓴다."""
    ff = f' font-family="{esc(font)}"' if font else ""
    spans = "".join(f'<tspan font-weight="{w}" fill="{c}">{esc(t)}</tspan>' for t, w, c in segs)
    s.add(f'<text x="{x}" y="{y}" font-size="{size}" dominant-baseline="central"{ff} xml:space="preserve">{spans}</text>')


s = Svg(960, 400)
s.text(480, 34, "같은 메모, 세 가지 모습", 20, 700)
SYM = C["rose"][1]
panels = [(30, "Markdown 원문", "메모장으로 열면"),
          (345, "Markdown이 보이는 모습", "AI 채팅 답변처럼"),
          (660, "HTML", "브라우저로 열면")]
for x, t, sub in panels:
    s.rect(x, 62, 270, 270, "gray", fill="#fafafa")
    s.text(x + 135, 84, t, 16, 700)
    s.text(x + 135, 106, sub, 13, 500, MUTED)
    s.rect(x + 20, 124, 230, 192, "gray", r=6, fill="#ffffff", sw=1.5)
# 1) 원문
for i, segs in enumerate([[("# ", 700, SYM), ("주간 회의", 500, INK)],
                          [("**", 700, SYM), ("결정:", 500, INK), ("**", 700, SYM), (" 예산 확정", 500, INK)],
                          [("- ", 700, SYM), ("광고 시안 검토", 500, INK)],
                          [("- ", 700, SYM), ("다음 회의 12/14", 500, INK)]]):
    rich(s, 66, 156 + i * 40, segs, 15, MONO)
s.arrow(302, 220, 343, 220)
# 2) 보이는 모습
s.text(381, 156, "주간 회의", 21, 800, anchor="start")
rich(s, 381, 202, [("결정:", 800, INK), (" 예산 확정", 400, INK)], 15)
rich(s, 381, 242, [("•  광고 시안 검토", 400, INK)], 15)
rich(s, 381, 276, [("•  다음 회의 12/14", 400, INK)], 15)
# 3) HTML 화면
bx = 680
s.add(f'<rect x="{bx}" y="124" width="230" height="22" rx="6" fill="#f3f4f6"/>')
for i in range(3):
    s.add(f'<circle cx="{bx + 14 + i * 13}" cy="135" r="4" fill="#d1d5db"/>')
s.add(f'<rect x="{bx}" y="146" width="230" height="42" fill="{C["blue"][1]}"/>')
s.text(bx + 16, 167, "주간 회의", 17, 700, "#ffffff", "start")
s.add(f'<rect x="{bx + 16}" y="200" width="140" height="28" rx="14" fill="{C["green"][0]}" stroke="{C["green"][1]}" stroke-width="1.5"/>')
s.text(bx + 86, 214, "결정 · 예산 확정", 13, 700, C["green"][1])
for i, t in enumerate(["광고 시안 검토", "다음 회의 12/14"]):
    y = 244 + i * 24
    s.add(f'<rect x="{bx + 16}" y="{y - 6}" width="12" height="12" rx="2" fill="#ffffff" stroke="{LINE}" stroke-width="1.5"/>')
    s.text(bx + 36, y, t, 13, 500, INK, "start")
s.add(f'<rect x="{bx + 140}" y="284" width="76" height="26" rx="6" fill="{C["violet"][1]}"/>')
s.text(bx + 178, 297, "확인 완료", 12, 700, "#ffffff")
# 아래 설명
s.text(322, 362, "Markdown — 기호를 붙인 텍스트. 그대로 열어도 읽힌다", 14, 600, MUTED)
s.text(795, 362, "HTML — 색·버튼까지 브라우저가 그려 준다", 14, 600, MUTED)
s.save("u2_markdown_vs_html.svg")

# 3단원. 용어 위계 -----------------------------------------------------------
s = Svg(960, 400)
s.rect(30, 20, 900, 360, "gray", fill="#fafafa")
s.text(480, 50, "에이전틱 시스템 — 업무 목표를 위해 LLM·도구·자료·작업 흐름을 엮은 전체", 17, 700)
s.box(70, 90, 300, 110, "워크플로", "blue", 19, 700, "사람이 순서를 정해 둔 흐름 (예: n8n)")
s.box(590, 90, 300, 110, "에이전트", "violet", 19, 700, "LLM이 다음 단계를 스스로 판단")
s.add('<path d="M380,145 L580,145" stroke="#9ca3af" stroke-width="2.2" marker-end="url(#ah)" marker-start="url(#ah)"/>')
s.text(480, 128, "섞어 쓸 수 있다", 13, 500, MUTED)
s.text(480, 165, "사람이 정함 ↔ LLM이 판단", 13, 500, MUTED)
s.text(480, 232, "에이전트  =  LLM  +  하네스", 19, 700)
s.box(140, 262, 220, 86, "LLM", "violet", 18, 700, "판단과 생성")
s.text(400, 305, "+", 28, 700)
s.rect(440, 262, 400, 86, "amber")
s.text(640, 282, "하네스 — LLM을 뺀 나머지 소프트웨어", 15, 700)
for i, t in enumerate(["Context 구성", "도구 실행", "멈출 시점 판단"]):
    s.rect(455 + i * 128, 300, 116, 34, "gray", r=6, fill="#ffffff")
    s.text(513 + i * 128, 317, t, 13, 600)
s.save("u3_terms.svg")

# 3단원. 점진적 노출 — AGENTS.md와 스킬 --------------------------------------
MONO = "Consolas, 'D2Coding', 'Malgun Gothic', monospace"


def mono(s, x, y, t, size=13, color=INK, weight=500):
    s.add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" font-family="{esc(MONO)}" dominant-baseline="central">{esc(t)}</text>')


def filecard(s, x, y, w, name, bands, hh=26):
    """파일 카드: 파일명 머리띠 + 색 띠(bands: [(color, height)]). 띠 사이는 얇은 구분선만."""
    total = hh + sum(h for _, h in bands)
    cid = "clip_" + "".join(ch for ch in name if ch.isalnum()) + f"_{y}"
    s.add(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{total}" rx="8"/></clipPath>')
    s.add(f'<g clip-path="url(#{cid})">')
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{hh}" fill="#f3f4f6"/>')
    yy = y + hh
    for i, (col, h) in enumerate(bands):
        s.add(f'<rect x="{x}" y="{yy}" width="{w}" height="{h}" fill="{C[col][0]}"/>')
        line = "#d1d5db" if i == 0 else LINE
        s.add(f'<path d="M{x},{yy} L{x + w},{yy}" stroke="{line}" stroke-width="1"/>')
        yy += h
    s.add('</g>')
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{total}" rx="8" fill="none" stroke="{LINE}" stroke-width="1.5"/>')
    # 문서 아이콘 + 파일명
    ix, iy = x + 12, y + 6
    s.add(f'<path d="M{ix},{iy} L{ix + 8},{iy} L{ix + 12},{iy + 4} L{ix + 12},{iy + 14} L{ix},{iy + 14} Z" fill="#ffffff" stroke="{MUTED}" stroke-width="1.2" stroke-linejoin="round"/>')
    s.text(x + 32, y + hh / 2, name, 13, 700, INK, "start")
    return y + hh


s = Svg(960, 570)
s.text(480, 32, "스킬은 필요한 만큼만 맥락에 들어간다 — 점진적 노출", 20, 700)
# 왼쪽: 스킬 폴더의 구조 — 세 파일은 같은 폴더의 형제
s.rect(30, 60, 300, 462, "gray", fill="#fafafa", dash=True)
s.text(180, 82, "스킬 폴더 — 주간보고/", 15, 700, MUTED)
fx, fw = 50, 260
# SKILL.md: 앞부분(이름·설명) + 본문(절차)
top = filecard(s, fx, 100, fw, "SKILL.md", [("violet", 94), ("rose", 98)])
for i, t in enumerate(["---", "name: 주간보고", "description: 주간 보고서를", "쓸 때 사용", "---"]):
    mono(s, 64 + (36 if i == 3 else 0), top + 11 + i * 18, t, 13, C["violet"][1] if t == "---" else INK)
b = top + 94
mono(s, 64, b + 16, "## 절차", 13, INK, 700)
for i, t in enumerate(["1. 이번 주 자료를 모은다", "2. 집계.py로 수치를 낸다", "3. 양식.md에 맞춰 쓴다"]):
    s.text(64, b + 40 + i * 22, t, 13, 500, INK, "start")
# 참고 파일 · 스크립트
for y, name, lines in [(332, "양식.md", ["# 주간 보고 양식", "1. 이번 주 한 일 …"]),
                       (424, "집계.py", ["# 이번 주 수치를 합산", "print(합계표)"])]:
    top = filecard(s, fx, y, fw, name, [("green", 52)])
    for i, t in enumerate(lines):
        mono(s, 64, top + 15 + i * 22, t, 13, INK, 700 if i == 0 and name == "양식.md" else 500)
# 오른쪽: 시점별 컨텍스트 윈도우
heads = [("① 세션 시작", "항상 들어가는 것"),
         ("② “주간 보고 써 줘”", "스킬 본문을 불러옴"),
         ("③ 절차를 따라가며", "가리킨 파일을 읽고 실행")]
blocks = [("AGENTS.md", "blue"), ("스킬 이름·설명들", "violet"),
          ("사용자 요청", "gray"), ("주간보고 본문", "rose"),
          ("양식.md 내용", "green"), ("집계.py 실행 결과", "green")]
upto = [2, 4, 6]
cw, gap, x0 = 165, 30, 370
for c, ((h, sub), n) in enumerate(zip(heads, upto)):
    x = x0 + c * (cw + gap)
    s.text(x + cw / 2, 84, h, 14, 700)
    s.text(x + cw / 2, 106, sub, 12, 500, MUTED)
    s.rect(x, 124, cw, 398, "gray", r=10, fill="#ffffff")
    for i, (t, col) in enumerate(blocks[:n]):
        s.rect(x + 10, 136 + i * 48, cw - 20, 40, col, r=6)
        s.text(x + cw / 2, 156 + i * 48, t, 13, 600)
    if c < 2:
        s.arrow(x + cw + 3, 314, x + cw + gap - 3, 314)
s.text(647, 546, "각 칸 = 그 시점의 컨텍스트 윈도우", 13, 500, MUTED)
s.save("u3_progressive_disclosure.svg")

# 3단원. 에이전트 루프와 세션 ------------------------------------------------
s = Svg(960, 520)
s.text(480, 32, "세션 안에서 도는 에이전트 루프", 20, 700)
s.rect(40, 60, 640, 380, "gray", fill="#fafafa", dash=True)
s.text(360, 84, "세션 — 하나의 맥락을 이어 가는 작업 단위", 15, 600, MUTED)
s.rect(80, 110, 230, 290, "blue")
s.text(195, 134, "Context Window", 18, 700)
for i, t in enumerate(["지시", "대화 이력", "도구 실행 결과", "도구 실행 결과", "…"]):
    s.rect(100, 156 + i * 46, 190, 36, "gray", r=6, fill="#ffffff")
    s.text(195, 174 + i * 46, t, 14, 600)
s.box(420, 130, 200, 70, "LLM", "violet", 18, 700, "다음 단계 판단")
s.box(420, 300, 200, 70, "도구 실행", "amber", 18, 700, "MCP · CLI · Computer Use")
s.arrow(312, 165, 418, 165)
s.arrow(520, 202, 520, 298, label="호출", loff=(10, 0), lanchor="start")
s.arrow(418, 335, 312, 335, label="결과 추가")
s.arrow(622, 165, 690, 165)
s.text(760, 165, "완료·멈춤", 15, 700)
# persistent files
s.rect(730, 240, 200, 200, "green")
s.text(830, 264, "세션 밖에 저장해 둔 것", 14, 700)
for i, t in enumerate(["AGENTS.md", "SKILL.md", "메모리"]):
    s.rect(750, 290 + i * 46, 160, 36, "gray", r=6, fill="#ffffff")
    s.text(830, 308 + i * 46, t, 14, 600)
s.arrow(830, 442, 195, 402, dash=True, curve=(500, 540), label="새 세션에서도 다시 불러온다", loff=(0, -40))
s.save("u3_agent_loop.svg")

# 4단원. 평가를 통한 반복 개선 ----------------------------------------------
s = Svg(960, 400)
s.text(480, 34, "평가를 통한 반복 개선", 20, 700)
steps = [("기준 설정", "결과·완료 기준·예시", "blue"),
         ("실행", "에이전틱 시스템", "violet"),
         ("평가", "LLM as a Judge + 사람", "rose"),
         ("수정", "자료·지시·도구·흐름", "amber"),
         ("같은 사례로\n재확인", "수정 전후 비교", "green")]
bw, gap = 160, 26
x0 = (960 - (bw * 5 + gap * 4)) / 2
for i, (t, sub, col) in enumerate(steps):
    x = x0 + i * (bw + gap)
    s.rect(x, 90, bw, 92, col)
    s.text(x + bw / 2, 124, t, 17, 700)
    s.text(x + bw / 2, 162, sub, 12, 500, MUTED)
    if i < 4:
        s.arrow(x + bw + 2, 136, x + bw + gap - 2, 136)
xl = x0 + 4 * (bw + gap) + bw / 2
xf = x0 + 1 * (bw + gap) + bw / 2
s.arrow(xl, 184, xf, 184, dash=True, curve=((xl + xf) / 2, 280))
s.text((xl + xf) / 2, 262, "반복", 14, 500, MUTED)
s.rect(150, 300, 660, 74, "gray", dash=True)
s.text(480, 322, "HITL — 사람이 개입하는 지점", 16, 700)
s.text(480, 350, "결과 확인·수정  ·  실행 중 방향 수정  ·  다음 행동 승인", 14, 500, MUTED)
s.save("u4_eval_loop.svg")



def find_edge():
    for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"):
        if os.path.exists(p):
            return p
    return shutil.which("msedge") or shutil.which("chrome") or shutil.which("google-chrome")


if "--png" in sys.argv:
    browser = find_edge()
    if not browser:
        sys.exit("PNG 렌더링에 Edge 또는 Chrome이 필요합니다.")
    png_dir = os.path.join(OUT, "png")
    os.makedirs(png_dir, exist_ok=True)
    for name, w, h in SAVED:
        svg = os.path.join(OUT, name)
        png = os.path.join(png_dir, name[:-4] + ".png")
        subprocess.run([browser, "--headless", "--disable-gpu", "--hide-scrollbars",
                        "--force-device-scale-factor=2", f"--window-size={w},{h}",
                        f"--screenshot={png}", "file:///" + svg.replace(os.sep, "/")],
                       check=True, capture_output=True)
        print("png", os.path.basename(png))

print("ok", len(SAVED), "diagrams")
