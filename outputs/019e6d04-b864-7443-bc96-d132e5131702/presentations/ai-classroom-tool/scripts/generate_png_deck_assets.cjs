const fs = require("fs");
const path = require("path");
const { Canvas, FontLibrary } = require("C:/Users/zhihao/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/node_modules/skia-canvas");

const WORKSPACE = path.resolve(__dirname, "..");
const ASSET_DIR = path.join(WORKSPACE, "assets");
const SLIDES_DIR = path.join(WORKSPACE, "slides");
const W = 1280;
const H = 720;

fs.mkdirSync(ASSET_DIR, { recursive: true });
fs.mkdirSync(SLIDES_DIR, { recursive: true });

try {
  FontLibrary.use("Microsoft YaHei", "C:/Windows/Fonts/msyh.ttc");
  FontLibrary.use("Microsoft YaHei", "C:/Windows/Fonts/msyhbd.ttc");
} catch {}

const C = {
  paper: "#fbfbf7",
  white: "#ffffff",
  ink: "#25313a",
  muted: "#63707a",
  line: "#dce7e8",
  blue: "#36a8ff",
  blue2: "#dff4ff",
  coral: "#ff7468",
  coral2: "#ffe6e2",
  lime: "#9bdc55",
  lime2: "#edf9dc",
  yellow: "#ffd166",
  yellow2: "#fff5cc",
  mint: "#4fd1b8",
  mint2: "#def8f3",
  slate: "#303e49",
};

function absForJs(p) {
  return p.replace(/\\/g, "/");
}

function makeCanvas(width, height) {
  const canvas = new Canvas(width, height);
  const ctx = canvas.getContext("2d");
  ctx.imageSmoothingEnabled = true;
  return { canvas, ctx };
}

function roundRect(ctx, x, y, w, h, r) {
  const rr = Math.min(r, w / 2, h / 2);
  ctx.beginPath();
  ctx.moveTo(x + rr, y);
  ctx.lineTo(x + w - rr, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + rr);
  ctx.lineTo(x + w, y + h - rr);
  ctx.quadraticCurveTo(x + w, y + h, x + w - rr, y + h);
  ctx.lineTo(x + rr, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - rr);
  ctx.lineTo(x, y + rr);
  ctx.quadraticCurveTo(x, y, x + rr, y);
  ctx.closePath();
}

function fillRound(ctx, x, y, w, h, r, fill, stroke = null, sw = 1) {
  roundRect(ctx, x, y, w, h, r);
  ctx.fillStyle = fill;
  ctx.fill();
  if (stroke) {
    ctx.strokeStyle = stroke;
    ctx.lineWidth = sw;
    ctx.stroke();
  }
}

function shadow(ctx, color = "rgba(49,77,89,0.12)", blur = 22, offsetY = 10) {
  ctx.shadowColor = color;
  ctx.shadowBlur = blur;
  ctx.shadowOffsetX = 0;
  ctx.shadowOffsetY = offsetY;
}

function clearShadow(ctx) {
  ctx.shadowColor = "transparent";
  ctx.shadowBlur = 0;
  ctx.shadowOffsetX = 0;
  ctx.shadowOffsetY = 0;
}

function font(size, weight = 500) {
  return `${weight} ${size}px "Microsoft YaHei", "Arial", sans-serif`;
}

function text(ctx, value, x, y, opts = {}) {
  ctx.save();
  ctx.fillStyle = opts.color || C.ink;
  ctx.font = font(opts.size || 24, opts.weight || 500);
  ctx.textAlign = opts.align || "left";
  ctx.textBaseline = opts.baseline || "top";
  ctx.globalAlpha = opts.alpha ?? 1;
  ctx.fillText(value, x, y);
  ctx.restore();
}

function wrapText(ctx, value, x, y, maxWidth, lineHeight, opts = {}) {
  ctx.save();
  ctx.fillStyle = opts.color || C.muted;
  ctx.font = font(opts.size || 22, opts.weight || 400);
  ctx.textBaseline = "top";
  const chars = [...value];
  let line = "";
  const lines = [];
  for (const ch of chars) {
    const test = line + ch;
    if (ctx.measureText(test).width > maxWidth && line) {
      lines.push(line);
      line = ch;
    } else {
      line = test;
    }
  }
  if (line) lines.push(line);
  lines.forEach((ln, i) => ctx.fillText(ln, x, y + i * lineHeight));
  ctx.restore();
  return lines.length * lineHeight;
}

function chip(ctx, label, x, y, color, fill = "#fff", w = null) {
  ctx.font = font(18, 650);
  const width = w || Math.ceil(ctx.measureText(label).width + 30);
  fillRound(ctx, x, y, width, 34, 17, fill, color, 1.4);
  text(ctx, label, x + width / 2, y + 8, { size: 16, weight: 700, color, align: "center" });
  return width;
}

function iconCircle(ctx, x, y, r, fill, label, color = C.ink) {
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.fillStyle = fill;
  ctx.fill();
  text(ctx, label, x, y - 13, { size: 22, weight: 800, color, align: "center" });
}

function drawArrow(ctx, x1, y1, x2, y2, color = C.blue, width = 4) {
  ctx.save();
  ctx.strokeStyle = color;
  ctx.fillStyle = color;
  ctx.lineWidth = width;
  ctx.lineCap = "round";
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x2, y2);
  ctx.stroke();
  const angle = Math.atan2(y2 - y1, x2 - x1);
  const len = 12;
  ctx.beginPath();
  ctx.moveTo(x2, y2);
  ctx.lineTo(x2 - len * Math.cos(angle - Math.PI / 6), y2 - len * Math.sin(angle - Math.PI / 6));
  ctx.lineTo(x2 - len * Math.cos(angle + Math.PI / 6), y2 - len * Math.sin(angle + Math.PI / 6));
  ctx.closePath();
  ctx.fill();
  ctx.restore();
}

function drawTopBar(ctx, title, kicker = "AI教具 / 课堂支持工具") {
  chip(ctx, kicker, 72, 42, C.blue, C.blue2, 198);
  text(ctx, title, 72, 92, { size: 42, weight: 850, color: C.ink });
}

function drawPage(ctx, n) {
  text(ctx, String(n).padStart(2, "0"), W - 88, H - 62, { size: 20, weight: 800, color: "#8ea0a8" });
}

async function saveCanvas(canvas, filename) {
  const out = path.join(ASSET_DIR, filename);
  const png = await canvas.toBuffer("png");
  fs.writeFileSync(out, png);
  return out;
}

function drawBackground(n) {
  const { canvas, ctx } = makeCanvas(W, H);
  ctx.fillStyle = C.paper;
  ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = "#eef9fc";
  ctx.beginPath();
  ctx.arc(1110, 105, 170, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = "#fff3d0";
  ctx.beginPath();
  ctx.arc(96, 642, 124, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = "rgba(49,77,89,0.08)";
  ctx.lineWidth = 1;
  for (let x = 0; x < W; x += 64) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, H);
    ctx.stroke();
  }
  for (let y = 0; y < H; y += 64) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(W, y);
    ctx.stroke();
  }
  drawPage(ctx, n);
  return { canvas, ctx };
}

function dashboardMock(ctx, x, y, w, h) {
  shadow(ctx);
  fillRound(ctx, x, y, w, h, 22, C.white, "#d8e8ea", 1);
  clearShadow(ctx);
  fillRound(ctx, x + 18, y + 18, w - 36, 42, 14, "#eef9fc");
  chip(ctx, "课堂数据", x + 32, y + 23, C.blue, C.white, 104);
  chip(ctx, "AI出题", x + 146, y + 23, C.coral, C.coral2, 92);
  const kpis = [["学生数", "36", C.blue2, C.blue], ["今日活跃", "28", C.lime2, C.lime], ["均分正确率", "74%", C.yellow2, "#d69d00"]];
  kpis.forEach((k, i) => {
    const cx = x + 28 + i * ((w - 56) / 3);
    fillRound(ctx, cx, y + 82, (w - 72) / 3, 84, 18, k[2]);
    text(ctx, k[0], cx + 16, y + 99, { size: 16, weight: 650, color: C.muted });
    text(ctx, k[1], cx + 16, y + 124, { size: 31, weight: 850, color: k[3] });
  });
  for (let i = 0; i < 5; i++) {
    const yy = y + 198 + i * 44;
    fillRound(ctx, x + 30, yy, w - 60, 30, 12, i % 2 ? "#fbfdfe" : "#f3fafb");
    text(ctx, ["for 循环", "条件判断", "列表遍历", "函数返回", "字符串输出"][i], x + 48, yy + 7, { size: 15, weight: 600 });
    const p = [0.82, 0.47, 0.68, 0.55, 0.91][i];
    fillRound(ctx, x + w - 230, yy + 9, 130, 12, 6, "#e8eef0");
    fillRound(ctx, x + w - 230, yy + 9, 130 * p, 12, 6, p < 0.55 ? C.coral : C.lime);
    text(ctx, `${Math.round(p * 100)}%`, x + w - 84, yy + 4, { size: 15, weight: 750 });
  }
}

function formMock(ctx, x, y, w, h) {
  shadow(ctx, "rgba(49,77,89,0.10)", 20, 8);
  fillRound(ctx, x, y, w, h, 22, C.white, "#dbe8e9");
  clearShadow(ctx);
  text(ctx, "AI 出题设置", x + 26, y + 24, { size: 24, weight: 850 });
  const rows = [
    ["知识点", "for 循环", C.blue],
    ["题型", "选择题 / 编程题", C.coral],
    ["难度", "入门   基础   提升", C.lime],
    ["数量", "-   4   +", C.yellow],
    ["场景", "课堂练习", C.mint],
  ];
  rows.forEach((r, i) => {
    const yy = y + 74 + i * 54;
    text(ctx, r[0], x + 28, yy + 8, { size: 16, weight: 750, color: C.muted });
    fillRound(ctx, x + 108, yy, w - 136, 38, 14, "#f8fbfb", "#e1ecee");
    text(ctx, r[1], x + 126, yy + 9, { size: 17, weight: 700, color: r[2] });
  });
  fillRound(ctx, x + 26, y + h - 58, w - 52, 42, 18, C.blue);
  text(ctx, "生成练习草稿", x + w / 2, y + h - 47, { size: 18, weight: 850, color: C.white, align: "center" });
}

function codeBlock(ctx, x, y, w, h, title, lines) {
  fillRound(ctx, x, y, w, h, 18, "#26333d");
  text(ctx, title, x + 18, y + 14, { size: 17, weight: 800, color: "#d7f6ff" });
  ctx.font = "500 16px Consolas, monospace";
  ctx.fillStyle = "#f4fbff";
  lines.forEach((line, i) => ctx.fillText(line, x + 18, y + 48 + i * 24));
}

const elements = [];
function addElement(slide, file, x, y, w, h) {
  elements.push({ slide, file, x, y, w, h });
}

async function createElement(slide, name, w, h, draw) {
  const { canvas, ctx } = makeCanvas(w, h);
  draw(ctx, w, h);
  const file = `slide-${String(slide).padStart(2, "0")}-${name}.png`;
  await saveCanvas(canvas, file);
  return file;
}

async function buildAssets() {
  for (let i = 1; i <= 8; i++) {
    const bg = drawBackground(i);
    const bgFile = `slide-${String(i).padStart(2, "0")}-bg.png`;
    await saveCanvas(bg.canvas, bgFile);
    addElement(i, bgFile, 0, 0, W, H);
  }

  addElement(1, await createElement(1, "title", 570, 300, (ctx) => {
    chip(ctx, "本周汇报主题", 0, 0, C.coral, C.coral2, 136);
    text(ctx, "AI教具：课堂支持工具", 0, 60, { size: 52, weight: 900 });
    wrapText(ctx, "围绕教师端课堂数据看板与 AI 出题工作台，构建可观察、可响应、可练习的课堂闭环。", 4, 142, 520, 34, { size: 24, color: C.muted, weight: 500 });
    chip(ctx, "课堂数据", 4, 252, C.blue, C.blue2);
    chip(ctx, "AI出题", 130, 252, C.coral, C.coral2);
    chip(ctx, "学生闯关", 242, 252, C.lime, C.lime2);
  }), 74, 76, 570, 300);
  addElement(1, await createElement(1, "hero", 520, 430, (ctx) => {
    dashboardMock(ctx, 0, 0, 520, 430);
    iconCircle(ctx, 405, 67, 24, C.yellow, "AI", C.ink);
  }), 690, 128, 520, 430);
  addElement(1, await createElement(1, "loop", 1030, 88, (ctx) => {
    const labels = [["看见课堂", C.blue2, C.blue], ["发现卡点", C.coral2, C.coral], ["生成练习", C.yellow2, "#d69d00"], ["发布闯关", C.lime2, C.lime]];
    labels.forEach((l, i) => {
      const x = 8 + i * 257;
      fillRound(ctx, x, 12, 214, 62, 24, l[1], l[2]);
      text(ctx, l[0], x + 107, 30, { size: 22, weight: 850, color: l[2], align: "center" });
      if (i < labels.length - 1) drawArrow(ctx, x + 222, 43, x + 248, 43, C.muted, 3);
    });
  }), 126, 586, 1030, 88);

  addElement(2, await createElement(2, "title", 850, 140, (ctx) => {
    drawTopBar(ctx, "从“课后统计”变成“实时支持”");
    wrapText(ctx, "看板负责发现问题，AI 出题负责即时补充练习，教师始终保留最终判断权。", 74, 148, 760, 30, { size: 22, color: C.muted });
  }), 0, 0, 850, 190);
  addElement(2, await createElement(2, "before-after", 1120, 260, (ctx) => {
    [["过去：凭经验判断", C.coral2, C.coral, "学生哪里卡住？\n下一步讲什么？\n临时练习从哪来？"], ["现在：数据驱动响应", C.blue2, C.blue, "看全班正确率\n聚合高频错误\n生成针对性练习"]].forEach((p, i) => {
      const x = i ? 610 : 0;
      fillRound(ctx, x, 0, 500, 240, 26, p[1], p[2], 1.5);
      text(ctx, p[0], x + 30, 28, { size: 28, weight: 900, color: p[2] });
      p[3].split("\n").forEach((line, j) => {
        iconCircle(ctx, x + 52, 92 + j * 45, 14, C.white, "✓", p[2]);
        text(ctx, line, x + 82, 80 + j * 45, { size: 22, weight: 650 });
      });
    });
    drawArrow(ctx, 515, 118, 590, 118, C.yellow, 5);
  }), 80, 210, 1120, 260);
  addElement(2, await createElement(2, "loop", 960, 190, (ctx) => {
    const nodes = [["观察", C.blue], ["判断", C.coral], ["出题", C.yellow], ["练习", C.lime]];
    nodes.forEach((n, i) => {
      const x = 80 + i * 240;
      iconCircle(ctx, x, 74, 46, `${n[1]}33`, String(i + 1), n[1]);
      text(ctx, n[0], x, 132, { size: 24, weight: 900, color: n[1], align: "center" });
      if (i < nodes.length - 1) drawArrow(ctx, x + 58, 74, x + 178, 74, C.muted, 4);
    });
  }), 158, 486, 960, 190);

  addElement(3, await createElement(3, "title", 780, 150, (ctx) => {
    drawTopBar(ctx, "教师端入口：两个工具在同一工作台");
  }), 0, 0, 780, 150);
  addElement(3, await createElement(3, "console", 1080, 468, (ctx) => {
    shadow(ctx);
    fillRound(ctx, 0, 0, 1080, 468, 26, C.white, "#d9e8ea");
    clearShadow(ctx);
    fillRound(ctx, 24, 22, 1032, 58, 20, "#f2fafb");
    chip(ctx, "课堂数据", 44, 34, C.blue, C.white, 126);
    chip(ctx, "AI 出题", 182, 34, C.coral, C.coral2, 118);
    text(ctx, "教师端 /teacher/dashboard", 760, 40, { size: 18, weight: 700, color: C.muted });
    dashboardMock(ctx, 44, 112, 470, 310);
    formMock(ctx, 562, 112, 470, 310);
  }), 100, 176, 1080, 444);
  addElement(3, await createElement(3, "note", 800, 70, (ctx) => {
    text(ctx, "同一入口完成：查看课堂状态、切换学生视角、生成练习草稿。", 400, 18, { size: 25, weight: 800, color: C.ink, align: "center" });
  }), 240, 646, 800, 62);

  addElement(4, await createElement(4, "title", 880, 150, (ctx) => {
    drawTopBar(ctx, "课堂数据看板：快速判断全班学习情况");
  }), 0, 0, 880, 150);
  addElement(4, await createElement(4, "kpis", 1110, 128, (ctx) => {
    [["学生数", "36", C.blue2, C.blue], ["今日活跃", "28", C.lime2, C.lime], ["全班均分正确率", "74.2%", C.yellow2, "#d69d00"], ["题目数", "50", C.mint2, C.mint]].forEach((k, i) => {
      const x = i * 277;
      fillRound(ctx, x, 0, 244, 110, 24, k[2], k[3], 1.4);
      text(ctx, k[0], x + 22, 22, { size: 18, weight: 700, color: C.muted });
      text(ctx, k[1], x + 22, 50, { size: 38, weight: 900, color: k[3] });
    });
  }), 86, 166, 1110, 118);
  addElement(4, await createElement(4, "table", 720, 360, (ctx) => {
    fillRound(ctx, 0, 0, 720, 360, 24, C.white, "#dce9eb");
    text(ctx, "每题正确率", 28, 24, { size: 26, weight: 900 });
    const rows = [["Hello World", "输出", .92], ["判断成绩等级", "条件", .46], ["for 循环计数", "循环", .58], ["列表遍历", "列表", .72], ["函数返回值", "函数", .64]];
    rows.forEach((r, i) => {
      const y = 80 + i * 50;
      fillRound(ctx, 24, y, 672, 36, 12, i % 2 ? "#fbfdfe" : "#f4fafb");
      text(ctx, r[0], 44, y + 9, { size: 18, weight: 700 });
      text(ctx, r[1], 250, y + 10, { size: 16, weight: 700, color: C.muted });
      fillRound(ctx, 370, y + 12, 200, 12, 6, "#e7eef0");
      fillRound(ctx, 370, y + 12, 200 * r[2], 12, 6, r[2] < .6 ? C.coral : C.lime);
      text(ctx, `${Math.round(r[2] * 100)}%`, 604, y + 7, { size: 17, weight: 850, color: r[2] < .6 ? C.coral : C.lime });
    });
  }), 84, 312, 720, 348);
  addElement(4, await createElement(4, "insight", 360, 360, (ctx) => {
    fillRound(ctx, 0, 0, 360, 360, 24, C.blue2, C.blue, 1.4);
    iconCircle(ctx, 54, 56, 30, C.white, "!", C.blue);
    text(ctx, "全班共同卡点", 98, 34, { size: 26, weight: 900, color: C.blue });
    wrapText(ctx, "“判断成绩等级”正确率偏低，失败提交集中在条件分支与输出格式。", 34, 110, 290, 33, { size: 22, color: C.ink, weight: 650 });
    fillRound(ctx, 34, 256, 290, 58, 20, C.white);
    text(ctx, "建议：先复盘题目目标", 179, 274, { size: 22, weight: 850, color: C.blue, align: "center" });
  }), 844, 312, 360, 348);

  addElement(5, await createElement(5, "title", 920, 150, (ctx) => {
    drawTopBar(ctx, "高频错误与教学建议：把数据变成下一步动作");
  }), 0, 0, 920, 150);
  addElement(5, await createElement(5, "errors", 520, 430, (ctx) => {
    fillRound(ctx, 0, 0, 520, 430, 26, C.white, "#dce9eb");
    text(ctx, "高频错误", 30, 28, { size: 30, weight: 900 });
    [["SyntaxError", 34, C.coral], ["NameError", 21, C.blue], ["TypeError", 16, C.yellow], ["输出不一致", 27, C.lime]].forEach((r, i) => {
      const y = 84 + i * 76;
      fillRound(ctx, 30, y, 460, 54, 18, `${r[2]}22`, r[2]);
      text(ctx, r[0], 52, y + 15, { size: 21, weight: 850, color: r[2] });
      text(ctx, `${r[1]} 次`, 428, y + 15, { size: 20, weight: 850, color: r[2], align: "right" });
    });
  }), 78, 174, 520, 430);
  addElement(5, await createElement(5, "suggestions", 560, 430, (ctx) => {
    fillRound(ctx, 0, 0, 560, 430, 26, C.yellow2, "#f0d885");
    text(ctx, "AI 教学建议", 30, 28, { size: 30, weight: 900, color: "#a87900" });
    const cards = [["重点", "优先讲解「条件判断」", "先对照期望输出，再逐行检查。", C.coral], ["关注", "补充变量命名练习", "让学生说明每个变量的含义。", C.blue], ["观察", "保留列表遍历挑战", "作为课后巩固题继续提交。", C.lime]];
    cards.forEach((r, i) => {
      const y = 92 + i * 98;
      fillRound(ctx, 30, y, 500, 78, 20, C.white);
      chip(ctx, r[0], 50, y + 20, r[3], `${r[3]}20`, 68);
      text(ctx, r[1], 132, y + 16, { size: 21, weight: 900 });
      text(ctx, r[2], 132, y + 47, { size: 16, weight: 600, color: C.muted });
    });
  }), 642, 174, 560, 430);
  addElement(5, await createElement(5, "footer", 870, 66, (ctx) => {
    text(ctx, "功能重点：教师不只看到错误列表，还能得到可执行的讲解方向。", 435, 16, { size: 25, weight: 850, align: "center" });
  }), 204, 632, 870, 66);

  addElement(6, await createElement(6, "title", 900, 150, (ctx) => {
    drawTopBar(ctx, "AI 出题工作台：按课堂目标快速生成练习草稿");
  }), 0, 0, 900, 150);
  addElement(6, await createElement(6, "form", 430, 440, (ctx) => {
    formMock(ctx, 0, 0, 430, 440);
  }), 88, 172, 430, 440);
  addElement(6, await createElement(6, "types", 610, 206, (ctx) => {
    text(ctx, "支持题型", 0, 0, { size: 28, weight: 900 });
    [["选择题", C.blue], ["填空题", C.lime], ["代码改错题", C.coral], ["编程题", C.yellow]].forEach((r, i) => {
      const x = (i % 2) * 288;
      const y = 52 + Math.floor(i / 2) * 72;
      fillRound(ctx, x, y, 254, 54, 19, `${r[1]}24`, r[1], 1.4);
      text(ctx, r[0], x + 127, y + 15, { size: 22, weight: 900, color: r[1], align: "center" });
    });
  }), 594, 174, 610, 206);
  addElement(6, await createElement(6, "preview", 610, 220, (ctx) => {
    fillRound(ctx, 0, 0, 610, 220, 24, C.white, "#dce9eb");
    text(ctx, "生成后先成为“教师草稿”", 28, 24, { size: 26, weight: 900 });
    [["1", "题目列表"], ["2", "逐题编辑"], ["3", "保存草稿"], ["4", "编程题发布"]].forEach((r, i) => {
      const x = 30 + i * 142;
      iconCircle(ctx, x + 43, 104, 34, [C.blue2, C.coral2, C.yellow2, C.lime2][i], r[0], [C.blue, C.coral, "#d69d00", C.lime][i]);
      text(ctx, r[1], x + 43, 154, { size: 18, weight: 850, align: "center" });
    });
  }), 594, 404, 610, 220);

  addElement(7, await createElement(7, "title", 880, 150, (ctx) => {
    drawTopBar(ctx, "预览、编辑、保存：AI 生成后仍由教师把关");
  }), 0, 0, 880, 150);
  addElement(7, await createElement(7, "list", 310, 420, (ctx) => {
    fillRound(ctx, 0, 0, 310, 420, 24, C.white, "#dce9eb");
    text(ctx, "题目列表", 28, 24, { size: 26, weight: 900 });
    [["选择题", C.blue], ["编程题", C.lime], ["填空题", C.yellow], ["代码改错", C.coral]].forEach((r, i) => {
      const y = 82 + i * 76;
      fillRound(ctx, 26, y, 258, 56, 18, i === 1 ? C.lime2 : "#f7fbfb", i === 1 ? C.lime : "#e1ecee");
      text(ctx, r[0], 46, y + 17, { size: 20, weight: 850, color: r[1] });
    });
  }), 72, 176, 310, 420);
  addElement(7, await createElement(7, "editor", 480, 420, (ctx) => {
    fillRound(ctx, 0, 0, 480, 420, 24, C.white, "#dce9eb");
    text(ctx, "编辑第 2 题", 28, 24, { size: 28, weight: 900 });
    [["题目标题", "for 循环输出任务"], ["题目描述", "编写程序输出两行内容"], ["答案/解析", "对照期望输出检查"], ["提示", "只推进一步，不直接给答案"]].forEach((r, i) => {
      const y = 78 + i * 76;
      text(ctx, r[0], 32, y, { size: 16, weight: 800, color: C.muted });
      fillRound(ctx, 30, y + 24, 420, 36, 12, "#f8fbfb", "#e1ecee");
      text(ctx, r[1], 46, y + 32, { size: 17, weight: 650 });
    });
    fillRound(ctx, 300, 362, 150, 38, 18, C.blue);
    text(ctx, "保存草稿", 375, 371, { size: 18, weight: 900, color: C.white, align: "center" });
  }), 410, 176, 480, 420);
  addElement(7, await createElement(7, "code", 300, 420, (ctx) => {
    codeBlock(ctx, 0, 0, 300, 184, "起始代码", ["# 输出任务文本", "print(\"...\")", "print(\"...\")"]);
    codeBlock(ctx, 0, 212, 300, 158, "期望输出", ["for ready", "基础 practice"]);
    fillRound(ctx, 0, 386, 300, 34, 16, C.coral2, C.coral);
    text(ctx, "教师审核后再发布", 150, 394, { size: 17, weight: 900, color: C.coral, align: "center" });
  }), 926, 176, 300, 420);
  addElement(7, await createElement(7, "footer", 880, 70, (ctx) => {
    text(ctx, "设计原则：AI 提高生成效率，教师负责质量审核和课堂适配。", 440, 18, { size: 25, weight: 850, align: "center" });
  }), 200, 632, 880, 70);

  addElement(8, await createElement(8, "title", 900, 150, (ctx) => {
    drawTopBar(ctx, "发布到学生闯关：形成课堂闭环");
  }), 0, 0, 900, 150);
  addElement(8, await createElement(8, "chain", 1120, 250, (ctx) => {
    const nodes = [["看板发现问题", C.blue], ["生成练习草稿", C.coral], ["教师审核保存", C.yellow], ["发布到闯关", C.lime], ["学生练习提交", C.mint]];
    nodes.forEach((n, i) => {
      const x = 8 + i * 222;
      fillRound(ctx, x, 48, 180, 120, 28, `${n[1]}22`, n[1], 1.6);
      iconCircle(ctx, x + 90, 86, 26, C.white, String(i + 1), n[1]);
      text(ctx, n[0], x + 90, 126, { size: 20, weight: 900, color: n[1], align: "center" });
      if (i < nodes.length - 1) drawArrow(ctx, x + 190, 108, x + 214, 108, C.muted, 4);
    });
  }), 80, 170, 1120, 250);
  addElement(8, await createElement(8, "outcomes", 1080, 170, (ctx) => {
    [["教师", "更快发现问题、调整讲解重点", C.blue2, C.blue], ["学生", "继续在熟悉的闯关体验中练习", C.lime2, C.lime], ["课堂", "形成可观察、可干预、可巩固的循环", C.yellow2, "#d69d00"]].forEach((c, i) => {
      const x = i * 360;
      fillRound(ctx, x, 0, 320, 150, 26, c[2], c[3], 1.4);
      text(ctx, c[0], x + 28, 24, { size: 28, weight: 900, color: c[3] });
      wrapText(ctx, c[1], x + 28, 72, 260, 28, { size: 20, weight: 650, color: C.ink });
    });
  }), 104, 438, 1080, 170);
  addElement(8, await createElement(8, "close", 760, 60, (ctx) => {
    text(ctx, "从工具页面升级为课堂支持链路：观察 → 出题 → 审核 → 练习 → 反馈。", 380, 12, { size: 24, weight: 900, color: C.ink, align: "center" });
  }), 260, 640, 760, 60);

  const bySlide = Array.from({ length: 8 }, (_, i) => elements.filter((el) => el.slide === i + 1));
  bySlide.forEach((els, i) => {
    const n = String(i + 1).padStart(2, "0");
    const body = [
      `export async function slide${n}(presentation, ctx) {`,
      `  const slide = presentation.slides.add();`,
      ...els.map((el, idx) => {
        const p = absForJs(path.join(ASSET_DIR, el.file));
        return `  await ctx.addImage(slide, { path: ${JSON.stringify(p)}, x: ${el.x}, y: ${el.y}, width: ${el.w}, height: ${el.h}, fit: "contain", alt: ${JSON.stringify(`slide ${n} png layer ${idx + 1}`)}, name: ${JSON.stringify(`s${n}-${path.basename(el.file, ".png")}`)} });`;
      }),
      `  return slide;`,
      `}`,
      "",
    ].join("\n");
    fs.writeFileSync(path.join(SLIDES_DIR, `slide-${n}.mjs`), body, "utf8");
  });

  fs.writeFileSync(path.join(WORKSPACE, "asset-manifest.json"), JSON.stringify(elements, null, 2), "utf8");
}

buildAssets().catch((err) => {
  console.error(err.stack || err.message || String(err));
  process.exit(1);
});
