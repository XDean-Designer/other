/* ===== 水单流程壳 + 识别结果可编辑 ===== */
var recogTimer = null;
var toastTimer = null;
var autoWaterTimer = null;
var detectKind = "water";
var waterSampleId = "jjf";
var currentFlowScreen = "home";
var editState = null;
var pickStaffRoleIdx = -1;
var stationAskPending = false;

/* 本店工位配置：现网 typeOfWork 3/2/1 + WorkstationMappingUtils 自定义名；非工位模式店不弹映射 */
var SHOP_STATION_ENABLED = true;
var LIVE_STATIONS = ["大工", "中工", "小工"];
var billedSerials = {};
var LIVE_STAFFS = [
  { id: "st0", name: "顾清扬", role: "店主", avatar: "_live/billing-assets/emp-avatars/man-e.jpg" },
  { id: "st1", name: "林屿森", role: "美容师", avatar: "_live/billing-assets/emp-avatars/man-a.jpg" },
  { id: "st2", name: "何苏叶", role: "店长", avatar: "_live/billing-assets/emp-avatars/woman-a.jpg" },
  { id: "st3", name: "阿Ken", role: "美容师", avatar: "_live/billing-assets/emp-avatars/man-b.jpg" },
  { id: "st4", name: "Lisa", role: "美甲师", avatar: "_live/billing-assets/emp-avatars/woman-b.jpg" }
];
var LIVE_PAYS = {
  member: "会员卡支付",
  card: "会员卡支付",
  alipay: "支付宝",
  wechat: "微信",
  meituan: "美团",
  dianping: "大众点评",
  douyin: "抖音",
  koubei: "口碑",
  cash: "现金",
  bank: "银行卡",
  credit: "信用卡",
  manager: "经理签单",
  other_group: "其他平台团购"
};
var pickStaffPendingId = null;
var pickStaffAdd = false;

/* 本店价目表（演示）：结构同开单结账 2.0 价目 sheet（项目/产品 Tab + 分组） */
var WATER_PRICE = {
  project: {
    groups: ["剪发", "烫染", "护理"],
    items: [
      { g: "剪发", name: "洗剪吹", price: 68 },
      { g: "剪发", name: "洗吹", price: 38 },
      { g: "剪发", name: "单剪", price: 48 },
      { g: "剪发", name: "儿童剪", price: 30 },
      { g: "剪发", name: "造型", price: 58 },
      { g: "烫染", name: "冷烫", price: 288 },
      { g: "烫染", name: "数码烫", price: 388 },
      { g: "烫染", name: "日系染色", price: 268 },
      { g: "烫染", name: "植物染", price: 328 },
      { g: "护理", name: "护发", price: 128 },
      { g: "护理", name: "头皮护理", price: 168 }
    ]
  },
  product: {
    groups: ["洗护", "造型"],
    items: [
      { g: "洗护", name: "洗发水", price: 98 },
      { g: "洗护", name: "发膜", price: 128 },
      { g: "造型", name: "发蜡", price: 88 }
    ]
  }
};
var priceUi = { tab: "project", group: "全部", pick: null };
var amtUi = { kind: "payable", str: "" };
var dateUi = { y: 0, m: 0, sel: "" };
var TODAY = "2026-12-07";
var PLUS_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>';
var TRASH_SVG = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="#929292" stroke-width="1.6" stroke-linecap="round"><path d="M4 7h16M9 7V5h6v2M6.5 7l1 12h9l1-12M10 11v5M14 11v5"/></svg>';
var MINUS_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M5 12h14"/></svg>';

var SCREEN_TIPS = {
  home: { title: "1 现网首页", intent: "顶栏「扫码」进入相机；系统自动分流水单 / 核销，无需选手动模式。" },
  cam: { title: "2 现网扫码壳", intent: "帧检测：纸单表格 → 水单识别；二维码 → 验券。判为水单后自动进入识别。" },
  unknown: { title: "2b 未知轻选", intent: "仅当自动识别不确定时出现一次：选手选水单或核销码。" },
  verify: { title: "2c 核销确认", intent: "现网核销确认弹窗；与水单开单分流互不影响。" },
  recog: { title: "3 识别中", intent: "调用识图 Agent，产出证据结构并套用本店学习词表。" },
  confirm: { title: "4 识别结果", intent: "本页可改字段；顾客/员工/支付走现网真页。必填齐后进现网结算。" },
  pickCust: { title: "4b 现网选择顾客", intent: "开单结账2.0 · s4 选择顾客真页；点会员或散客后回识别结果。" },
  bill2: { title: "5 现网开单结算", intent: "灌入开单第二步预填；用户再点结账落单。" }
};

var WATER_SAMPLES = {
  jjf: {
    id: "jjf",
    label: "精剪坊已填",
    photo: "精剪坊水单已填.jpg",
    serial: "0017357",
    date: "2026-12-03",
    gender: "男",
    cardNo: "25",
    rolesPrinted: ["设计师", "助理", "技师"],
    roles: [
      { raw: "①", matchedName: null },
      { raw: "秦", matchedName: null },
      { raw: "", matchedName: null }
    ],
    learn: "有卡号走会员列表；仅编号员工须手选后学习；支付无勾选时默认卡金。",
    conflicts: [
      { type: "block", text: "卡号「25」需进入顾客列表选择会员。" },
      { type: "warn", text: "设计师写「①」、助理写「秦」均未唯一命中员工库 → 须手选。" }
    ],
    shop: "精剪坊",
    items: [{ paper: "洗剪吹（金额格打勾，未写价）", name: "洗剪吹", tab: "project", group: "剪发", price: 68, paperPrice: null }],
    linePriceSrc: "价目原价 · 纸单未写价",
    orderAnchor: null,
    orderAnchorHint: "",
    payHint: "纸面无支付勾选 + 有卡号 → 默认会员卡支付：项目在次卡权益内扣次，否则扣储值；余额不足则支付置空（必填拦截）；欠款提醒沿用现网",
    remarkExtra: "",
    /* 待选会员时用中性剪影，避免插画浅色圆底在深色卡上像「白块」 */
    avatar: "_live/billing-assets/avatar_default.svg"
  },
  gms: {
    id: "gms",
    label: "高美丝已填",
    photo: "高美丝水单已填.jpg",
    serial: "0005595",
    date: "2026-12-03",
    gender: "",
    cardNo: "",
    rolesPrinted: ["发型师", "技师", "助理"],
    roles: [
      { raw: "小张", matchedName: "小张" },
      { raw: "", matchedName: null },
      { raw: "", matchedName: null }
    ],
    learn: "备注项目名优先；优惠只认合计/收银；无卡号则散客，支付不默认卡金。",
    conflicts: [
      { type: "conflict", text: "勾选「剪发」与备注「男孩洗剪吹」→ 备注优先为「洗剪吹」。" },
      { type: "warn", text: "应付锚 = 合计/收银 ¥30；8折/减5 不自动叠。" }
    ],
    shop: "高美丝",
    items: [{ paper: "勾选「剪发」；备注「男孩洗剪吹」", name: "洗剪吹", tab: "project", group: "剪发", price: 68, paperPrice: null }],
    linePriceSrc: "价目原价 · 纸单未写行价",
    orderAnchor: 30,
    orderAnchorHint: "纸单合计/收银 ¥30",
    payHint: "无卡号且无支付勾选 → 须选手动支付",
    remarkExtra: "男孩洗剪吹，会员卡享8折；洗剪吹固定减5元；折扣格8折",
    avatar: "_live/billing-assets/avatar_default.svg"
  },
  hjz: {
    id: "hjz",
    label: "绘剪造型（模拟填写）",
    photo: "绘剪造型水单.jpg",
    simulated: true,
    shop: "绘剪造型",
    serial: "0060516",
    date: "2026-12-06",
    dateNote: "纸面只写「12月6日」，年份空 → 补当年；补后若晚于今天则取上一年",
    gender: "女",
    cardNo: "",
    memberCircle: "member",
    rolesPrinted: ["设计师", "助理", "技师"],
    roles: [
      { raw: "Ken", matchedName: "阿Ken", appoint: true },
      { raw: "5", matchedName: null },
      { raw: "", matchedName: null }
    ],
    items: [
      { paper: "洗剪吹 ¥68", name: "洗剪吹", tab: "project", group: "剪发", price: 68, paperPrice: 68 },
      { paper: "染色 ¥288", name: "日系染色", tab: "project", group: "烫染", price: 268, paperPrice: 288, needConfirm: true },
      { paper: "产品 ¥98", name: "洗发水", tab: "product", group: "洗护", price: 98, paperPrice: 98, needConfirm: true }
    ],
    // 纸面支付格：团购 / 微支付 / 支付宝各有金额；消卡 = 会员卡支付（选会员后才落）
    paperPays: [
      { id: "other_group", amount: 100, paper: "团购 ¥100" },
      { id: "wechat", amount: 200, paper: "微支付 ¥200" },
      { id: "member", amount: 100, paper: "消卡 ¥100" }
    ],
    learn: "印制项目格带金额；分类格（染色/产品）按金额就近预选、须确认；团购默认「其他平台团购」；「现金合计」只作整单应付。",
    conflicts: [
      { type: "block", text: "圈「会员」但无卡号 → 须进选择顾客匹配会员。" },
      { type: "warn", text: "「染色」「产品」是分类格，已按金额就近预选「日系染色」「洗发水」，须点开确认。" },
      { type: "conflict", text: "纸面支付合计 ¥400（团购 100 + 微支付 200 + 消卡 100）≠ 现金合计 ¥434 → 应付取合计，支付须确认调平。" },
      { type: "warn", text: "助理写「5」未命中员工库 → 须手选；设计师「Ken」指定圈已圈 → 指定。" }
    ],
    linePriceSrc: "纸面行金额（分类格行价按纸面，不取价目）",
    orderAnchor: 434,
    orderAnchorHint: "纸单现金合计 ¥434",
    payHint: "纸面支付格有金额 → 按格预填组合支付；与合计不符须在支付 sheet 调平",
    remarkExtra: "",
    avatar: "_live/billing-assets/avatar_default.svg"
  }
};

function waterToast(msg) {
  var t = document.getElementById("flowToast");
  if (!t) return;
  t.textContent = msg;
  t.classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(function () { t.classList.remove("on"); }, 1600);
}
window.waterToast = waterToast;

function currentSample() {
  return WATER_SAMPLES[waterSampleId] || WATER_SAMPLES.jjf;
}

/** 行基价：纸面有行金额按纸面成交价，否则价目原价 × 数量 */
function itemBase(it) {
  return it.paperPrice != null ? it.paperPrice : it.unitPrice * it.qty;
}

/**
 * 整单锚写入行改价：按行基价比例分摊到分，尾差落末行；无锚则行应付 = 基价。
 * 手改过的行（manual）保持不动，锚只分到其余行。
 */
function rebalance(st) {
  st = st || editState;
  if (!st || !st.items.length) { if (st) st.payable = 0; return; }
  if (st.anchor == null) {
    st.items.forEach(function (it) { if (!it.manual) it.linePrice = r2(itemBase(it)); });
  } else {
    var free = st.items.filter(function (it) { return !it.manual; });
    var fixed = r2(st.items.reduce(function (s, it) { return s + (it.manual ? it.linePrice : 0); }, 0));
    var rest = r2(st.anchor - fixed);
    var base = free.reduce(function (s, it) { return s + itemBase(it); }, 0);
    var acc = 0;
    free.forEach(function (it, i) {
      if (i === free.length - 1) it.linePrice = r2(rest - acc);
      else {
        it.linePrice = base > 0 ? r2(rest * itemBase(it) / base) : 0;
        acc = r2(acc + it.linePrice);
      }
    });
  }
  st.payable = r2(st.items.reduce(function (s, it) { return s + it.linePrice; }, 0));
}

function stationComboKey(s) {
  // 岗位映射按门店记忆：同样的栏名在不同门店各问一次
  return (s.shop || "") + "#" + (s.rolesPrinted || []).join("|");
}

function stationComboLabel(s) {
  return (s.rolesPrinted || []).join("|");
}

function stationStoreKey() {
  return "waterStationMap_v1";
}

/** file:// 或隐私模式 localStorage 可能不可用，用内存兜底，避免点击弹窗抛错无反应 */
var stationDecisionMem = {};

function readStationMap() {
  try {
    var raw = localStorage.getItem(stationStoreKey());
    if (raw) return JSON.parse(raw) || {};
  } catch (e) {}
  return stationDecisionMem;
}

function getStationDecision(combo) {
  var map = readStationMap();
  if (map[combo]) return map[combo];
  return stationDecisionMem[combo] || null;
}

function setStationDecision(combo, val) {
  stationDecisionMem[combo] = val;
  var map = readStationMap();
  map[combo] = val;
  try {
    localStorage.setItem(stationStoreKey(), JSON.stringify(map));
  } catch (e) {
    /* ignore QuotaExceeded / SecurityError on file:// */
  }
}

function closeStationDlg() {
  var dlg = document.getElementById("stationDlg");
  if (dlg) dlg.classList.remove("on");
  stationAskPending = false;
}

function applyStationChoice(mode) {
  var combo = stationComboKey(currentSample());
  // 先关弹窗，避免存储异常时界面卡住
  closeStationDlg();
  setStationDecision(combo, mode);
  applyStationMode(mode);
  waterToast(mode === "mapped" ? "已按此设置" : "先不修改，按顺序对应本店工位");
  renderConfirm();
  renderTips();
}

function buildEditState(s) {
  var decision = getStationDecision(stationComboKey(s));
  var filled = [];
  (s.roles || []).forEach(function (r, i) {
    if (r.raw) filled.push({ i: i, raw: r.raw, matchedName: r.matchedName });
  });
  var roles = (s.roles || []).map(function (r, i) {
    var label = s.rolesPrinted[i] || ("岗位" + (i + 1));
    var name = r.matchedName || null;
    return {
      printed: s.rolesPrinted[i] || label,
      label: label,
      raw: r.raw || "",
      staffName: name,
      staffId: name ? ("auto-" + name) : null,
      appoint: !!r.appoint,
      required: !!(r.raw && r.raw.trim())
    };
  });
  if (decision === "sequential") relabelSequential(roles);
  var hasCard = !!(s.cardNo && String(s.cardNo).trim());
  // 卡号优先：有卡号即会员路径（圈「非会员」只提示冲突）；无卡号但圈「会员」也须匹配会员
  var needMember = hasCard || s.memberCircle === "member";
  var items = (s.items || []).map(function (it) {
    return {
      paper: it.paper,
      name: it.name,
      tab: it.tab || "project",
      group: it.group || "",
      qty: it.qty || 1,
      unitPrice: it.price,
      paperPrice: it.paperPrice != null ? it.paperPrice : null,
      linePrice: 0,
      manual: false,
      needConfirm: !!it.needConfirm
    };
  });
  var paperPays = s.paperPays || [];
  var st = {
    sampleId: s.id,
    stationMode: decision, // mapped | sequential | null
    member: null,
    isGuest: !needMember,
    hasCard: hasCard,
    needMember: needMember,
    cardNo: s.cardNo || "",
    gender: s.gender || "",
    roles: roles,
    items: items,
    // 接口无整单应付字段：整单锚写入行改价（按行基价比例分摊，尾差落末行）
    anchor: s.orderAnchor != null ? s.orderAnchor : null,
    payable: 0,
    pays: paperPays.filter(function (p) { return p.id !== "member"; }).map(function (p) { return { id: p.id, amount: p.amount }; }),
    pendingMemberPay: (paperPays.find(function (p) { return p.id === "member"; }) || {}).amount || 0,
    payNeedConfirm: false,
    paysFor: null,
    remark: s.remarkExtra || "",
    serial: s.serial,
    date: s.date || "",
    avatar: s.avatar,
    linePriceSrc: s.linePriceSrc,
    orderAnchor: s.orderAnchor,
    learn: s.learn,
    conflicts: s.conflicts || [],
    projectNote: s.projectNote,
    payHint: s.payHint,
    rolesPrinted: s.rolesPrinted.slice()
  };
  rebalance(st);
  st.paysFor = st.payable;
  // 纸面支付合计与应付不符（含待落的消卡）→ 须在支付 sheet 调平
  if (paperPays.length) {
    var paperSum = r2(paperPays.reduce(function (a, p) { return a + p.amount; }, 0));
    st.payNeedConfirm = paperSum !== st.payable;
  }
  return st;
}

/** 先不修改：有纸面的岗位按顺序占本店工位，其余空岗顺延（供「添加员工」） */
function relabelSequential(roles) {
  var order = [];
  roles.forEach(function (r, i) { if (r.raw) order.push(i); });
  roles.forEach(function (r, i) { if (!r.raw) order.push(i); });
  order.forEach(function (i, pos) {
    roles[i].label = LIVE_STATIONS[pos] || ("工位" + (pos + 1));
  });
}

function applyStationMode(mode) {
  if (!editState) return;
  editState.stationMode = mode;
  if (mode === "sequential") {
    relabelSequential(editState.roles);
  } else {
    editState.roles.forEach(function (r) { r.label = r.printed; });
  }
}

function isRoleVisible(r) {
  return !!(r.raw || r.staffName || r.required);
}

function missingRequired() {
  var miss = [];
  if (!editState) return ["状态未就绪"];
  if (editState.needMember && !editState.member) {
    miss.push(editState.hasCard
      ? "请从顾客列表选择会员（卡号 " + editState.cardNo + "）"
      : "纸面圈选「会员」，请从顾客列表选择会员");
  }
  editState.roles.forEach(function (r) {
    if (r.required && !r.staffName) {
      miss.push(r.label + "未选员工（纸面「" + r.raw + "」）");
    }
  });
  if (!editState.items.length) miss.push("请选择项目");
  editState.items.forEach(function (it) {
    if (it.needConfirm) miss.push("请确认项目「" + it.name + "」（纸面：" + it.paper + "）");
  });
  if (!(editState.payable > 0)) miss.push("请填写应付金额");
  if (!editState.pays.length) miss.push("请选择支付方式");
  else if (editState.payNeedConfirm) {
    miss.push("纸面支付合计 ¥" + payTotal(editState.pays).toFixed(2) + " 与应付 ¥" + editState.payable.toFixed(2) + " 不一致，请确认支付");
  }
  return miss;
}

function payLabel(id) {
  if (!id) return "请选择";
  return LIVE_PAYS[id] || id;
}

function tipItem(cls, text) {
  return '<div class="tip-item' + (cls ? " " + cls : "") + '">' + text + "</div>";
}

function renderTips() {
  var lab = document.getElementById("tipScreenLab");
  var body = document.getElementById("tipBody");
  if (!body) return;
  var meta = SCREEN_TIPS[currentFlowScreen] || { title: currentFlowScreen, intent: "" };
  var s = currentSample();
  if (lab) lab.textContent = meta.title + " · 样本 " + s.label;
  var html = "";
  if (meta.intent) {
    html += '<div class="tip-sec"><h3>本屏意图</h3>' + tipItem("", meta.intent) + "</div>";
  }
  if (currentFlowScreen === "confirm" || currentFlowScreen === "bill2" || currentFlowScreen === "recog") {
    html += '<div class="tip-sec"><h3>本样本规则</h3>';
    html += tipItem("learn", (editState && editState.learn) || s.learn);
    ((editState && editState.conflicts) || s.conflicts || []).forEach(function (c) {
      html += tipItem(c.type, c.text);
    });
    html += tipItem("", "行金额来源：" + ((editState && editState.linePriceSrc) || s.linePriceSrc) + "。");
    if ((editState && editState.orderAnchor) != null || s.orderAnchor != null) {
      var a = editState ? editState.orderAnchor : s.orderAnchor;
      html += tipItem("warn", "页内应付数字优先合计/收银 ¥" + Number(a).toFixed(2) + "。");
    }
    html += tipItem("", (editState && editState.payHint) || s.payHint || "");
    var mode = editState && editState.stationMode;
    if (mode === "mapped") html += tipItem("learn", "本店已接受水单岗位映射：" + stationComboLabel(s));
    else if (mode === "sequential") html += tipItem("warn", "已选取消：人员按顺序对本店工位（" + LIVE_STATIONS.join("/") + "）。");
    else html += tipItem("", "将询问：店里工位是否叫「" + stationComboLabel(s) + "」（每店每种版式只问一次；非工位模式门店不弹）。");
    if (s.dateNote) html += tipItem("warn", s.dateNote + "。");
    if (s.simulated) html += tipItem("warn", "本样本为模拟填写数据（空白水单图），用于演示多项目、分类格、纸面支付金额。");
    html += tipItem("", "红号写入现网「手工单号」；开单日期预填纸单日期（超出可回溯范围则今天并提示）。");
    html += tipItem("", "同店 + 手工单号 + 日期已开过单 → 识别结果顶部提示，可查看或继续开单。");
    html += tipItem("", "识别结果字段均可点改；手选映射在收银成功后才写入本店词表。");
    html += "</div>";
    if (currentFlowScreen === "confirm" && editState) {
      var missTips = missingRequired();
      if (missTips.length) {
        html += '<div class="tip-sec"><h3>待补齐</h3>';
        missTips.forEach(function (m) { html += tipItem("block", m); });
        html += "</div>";
      }
    }
  } else if (currentFlowScreen === "cam") {
    html += '<div class="tip-sec"><h3>演示</h3>' +
      tipItem("", "当前样本预览图：" + s.photo) + "</div>";
  }
  if (!html) html = '<div class="tip-empty">本屏无额外方案 tips。</div>';
  body.innerHTML = html;
}

var EDIT_MASKS = ["liveStaffMask", "livePayMask", "livePriceMask", "liveAmtMask", "liveManualMask", "liveDateMask", "liveRemarkMask"];

function closeSheets() {
  EDIT_MASKS.forEach(function (id) {
    var el = document.getElementById(id);
    if (el) el.classList.remove("on", "is-alloc");
  });
  pickStaffPendingId = null;
}

function needMark(text) {
  return '<span class="need-wrap">' +
    '<span class="need-ico" aria-hidden="true">' +
    '<svg viewBox="0 0 16 16" width="14" height="14">' +
    '<circle cx="8" cy="8" r="7.25" fill="#FFF2F2" stroke="#F32F41" stroke-width="1.5"/>' +
    '<path d="M8 4.2v5.2" stroke="#F32F41" stroke-width="1.6" stroke-linecap="round"/>' +
    '<circle cx="8" cy="11.6" r="1" fill="#F32F41"/>' +
    "</svg></span>" +
    '<span class="need">' + text + "</span></span>";
}

function applyStaffPick(sid) {
  if (!editState || pickStaffRoleIdx < 0) { closeSheets(); return; }
  var st = LIVE_STAFFS.find(function (x) { return x.id === sid; });
  if (!st) return;
  var r = editState.roles[pickStaffRoleIdx];
  r.staffId = st.id;
  r.staffName = st.name;
  r.appoint = pickStaffAppoint;
  var added = pickStaffAdd;
  closeSheets();
  waterToast(added
    ? ("已添加 " + r.label + " " + st.name)
    : ("已记下「" + (r.raw || r.label) + "」→" + st.name + "（收银后入词表）"));
  renderConfirm();
  renderBill();
  renderTips();
}

var pickStaffAppoint = false;

function syncRoleSeg() {
  var wrap = document.getElementById("liveStaffRoleWrap");
  var seg = document.getElementById("liveStaffRoleSeg");
  if (!wrap || !seg) return;
  wrap.hidden = !pickStaffAdd;
  if (!pickStaffAdd) return;
  var free = [];
  editState.roles.forEach(function (r, i) { if (!isRoleVisible(r)) free.push(i); });
  seg.innerHTML = free.map(function (i) {
    return '<button type="button" data-ri="' + i + '" class="' + (i === pickStaffRoleIdx ? "on" : "") + '">' +
      editState.roles[i].label + "</button>";
  }).join("");
  seg.querySelectorAll("[data-ri]").forEach(function (b) {
    b.onclick = function () {
      pickStaffRoleIdx = Number(b.getAttribute("data-ri"));
      syncRoleSeg();
    };
  });
}

function openLiveStaff(roleIdx, opts) {
  if (!editState) return;
  opts = opts || {};
  closeSheets();
  pickStaffAdd = !!opts.add;
  pickStaffRoleIdx = roleIdx;
  var role = editState.roles[roleIdx];
  pickStaffAppoint = !pickStaffAdd && !!(role && role.appoint);
  syncRoleSeg();
  var title = document.getElementById("liveStaffTitle");
  if (title) title.textContent = pickStaffAdd ? "添加员工" : ("选择" + (role ? role.label : "员工"));
  var curId = role && role.staffId ? role.staffId : null;
  var body = document.getElementById("liveStaffBody");
  if (body) {
    body.querySelectorAll(".sp-pick-row").forEach(function (row) {
      var sid = row.getAttribute("data-sid");
      row.classList.toggle("is-on", !!curId && sid === curId);
      row.onclick = function () { applyStaffPick(sid); };
    });
  }
  var mask = document.getElementById("liveStaffMask");
  if (mask) mask.classList.add("on");
}

/* ---- 支付：同现网开单结账 2.0 确认支付 sheet（多方式组合、点空框自动补余额、会员卡二级分配） ---- */
var PAY_CARD = { name: "美发卡3000元", rechargeAvail: 3000, giftAvail: 1000, principalShow: "119", giftShow: "210" };
var payUi = { payable: 0, alloc: { recharge: 0, gift: 0 } };

function r2(n) { return Math.round((Number(n) || 0) * 100) / 100; }
function payTotal(pays) { return r2((pays || []).reduce(function (s, p) { return s + p.amount; }, 0)); }

function payText(pays) {
  if (!pays || !pays.length) return "";
  if (pays.length === 1) return payLabel(pays[0].id);
  return pays.map(function (p) { return payLabel(p.id) + " ¥" + p.amount.toFixed(2); }).join(" + ");
}

/** 应付变动后：单一方式跟随新应付；组合支付合计对不上则清空重选 */
function syncPaysToPayable() {
  if (!editState) return;
  var payable = r2(editState.payable);
  var changed = editState.paysFor !== payable;
  editState.paysFor = payable;
  if (!changed || !editState.pays.length) return;
  // 纸面预填待确认时不自动改，留给支付 sheet 调平
  if (editState.payNeedConfirm) return;
  if (editState.pays.length === 1) {
    var p = editState.pays[0];
    p.amount = payable;
    if (p.id === "member") {
      var r = Math.min(payable, PAY_CARD.rechargeAvail);
      p.alloc = { recharge: r, gift: r2(payable - r) };
    }
  } else if (payTotal(editState.pays) !== payable) {
    editState.pays = [];
    waterToast("应付已变，请重新选择支付方式");
  }
}

function payBoxes() {
  var list = document.getElementById("paySheetList");
  return list ? Array.prototype.slice.call(list.querySelectorAll("[data-pay-box]")).filter(function (b) {
    return !b.closest("[hidden]");
  }) : [];
}
function payBoxVal(box) {
  var inp = box && box.querySelector(".pay-amt");
  var n = inp ? parseFloat(String(inp.value).replace(/,/g, "")) : 0;
  return isFinite(n) ? Math.max(0, r2(n)) : 0;
}
function setPayBoxVal(box, amount) {
  var inp = box && box.querySelector(".pay-amt");
  if (!inp) return;
  var n = Math.max(0, r2(amount));
  inp.value = n.toFixed(2);
  box.classList.toggle("on", n > 0);
}
function memberBox() { return document.querySelector('#paySheetList [data-pay-box="member"]'); }

function defaultMemberAlloc(m) {
  var r = Math.min(m, PAY_CARD.rechargeAvail);
  var g = r2(m - r);
  if (g > PAY_CARD.giftAvail) g = PAY_CARD.giftAvail;
  return { recharge: r, gift: g };
}

function applyPayBoxFill(box) {
  var others = 0;
  payBoxes().forEach(function (b) { if (b !== box) others += payBoxVal(b); });
  others = r2(others);
  if (others > 0 && others < payUi.payable) {
    setPayBoxVal(box, payUi.payable - others);
  } else {
    payBoxes().forEach(function (b) { if (b !== box) setPayBoxVal(b, 0); });
    setPayBoxVal(box, payUi.payable);
  }
  if (box.getAttribute("data-pay-box") === "member") payUi.alloc = defaultMemberAlloc(payBoxVal(box));
}

function onPayBoxTap(box) {
  if (box.getAttribute("data-pay-box") === "member") {
    // 首次点击填额并留在列表；已有金额再点进入扣款分配
    if (payBoxVal(box) === 0) applyPayBoxFill(box);
    else openPayAlloc();
    return;
  }
  if (payBoxVal(box) === 0) applyPayBoxFill(box);
  var inp = box.querySelector(".pay-amt");
  if (inp) setTimeout(function () { inp.focus(); try { inp.select(); } catch (e) {} }, 0);
}

function openLivePay() {
  if (!editState) return;
  closeSheets();
  payUi.payable = r2(editState.payable);
  var amt = document.getElementById("livePayAmt");
  if (amt) amt.textContent = payUi.payable.toFixed(2);
  var rowMem = document.getElementById("payRowMember");
  if (rowMem) rowMem.hidden = !editState.member;
  var cn = document.getElementById("payMemberCardName");
  if (cn) cn.textContent = PAY_CARD.name;
  var pEl = document.getElementById("payMemberPrincipal");
  if (pEl) pEl.textContent = "¥" + PAY_CARD.principalShow;
  var gEl = document.getElementById("payMemberGift");
  if (gEl) gEl.textContent = "¥" + PAY_CARD.giftShow;
  var list = document.getElementById("paySheetList");
  if (list) list.querySelectorAll("[data-pay-box]").forEach(function (b) { setPayBoxVal(b, 0); });
  payUi.alloc = { recharge: 0, gift: 0 };
  (editState.pays || []).forEach(function (p) {
    if (p.id === "member" && !editState.member) return;
    var b = document.querySelector('#paySheetList [data-pay-box="' + p.id + '"]');
    if (b) setPayBoxVal(b, p.amount);
    if (p.id === "member") payUi.alloc = p.alloc || defaultMemberAlloc(p.amount);
  });
  if (list) list.scrollTop = 0;
  var mask = document.getElementById("livePayMask");
  if (mask) { mask.classList.remove("is-alloc"); mask.classList.add("on"); }
}

function confirmLivePay() {
  var pays = [];
  payBoxes().forEach(function (b) {
    var v = payBoxVal(b);
    if (v <= 0) return;
    var id = b.getAttribute("data-pay-box");
    var p = { id: id, amount: v };
    if (id === "member") p.alloc = { recharge: payUi.alloc.recharge, gift: payUi.alloc.gift };
    pays.push(p);
  });
  if (!pays.length) { waterToast("请选择支付方式"); return; }
  if (payTotal(pays) + 0.001 < payUi.payable) { waterToast("支付金额不足"); return; }
  editState.pays = pays;
  editState.payNeedConfirm = false;
  editState.paysFor = r2(editState.payable);
  closeSheets();
  refreshAll();
}

function allocInp(kind) { return document.getElementById(kind === "gift" ? "payAllocGift" : "payAllocRecharge"); }
function allocVal(kind) {
  var el = allocInp(kind);
  var n = el ? parseFloat(String(el.value).replace(/,/g, "")) : 0;
  return isFinite(n) ? Math.max(0, r2(n)) : 0;
}
function setAllocVal(kind, amount) {
  var el = allocInp(kind);
  var box = document.querySelector('[data-alloc-box="' + kind + '"]');
  var n = Math.max(0, r2(amount));
  if (el) el.value = n.toFixed(2);
  if (box) box.classList.toggle("on", n > 0);
}

function openPayAlloc() {
  var m = payBoxVal(memberBox());
  if (m <= 0) return;
  var set = function (id, t) { var el = document.getElementById(id); if (el) el.textContent = t; };
  set("payAllocCardName", PAY_CARD.name);
  set("payAllocRechargeAvail", "¥" + PAY_CARD.rechargeAvail);
  set("payAllocGiftAvail", "¥" + PAY_CARD.giftAvail);
  var prev = r2(payUi.alloc.recharge + payUi.alloc.gift);
  var a = prev > 0 && Math.abs(prev - m) < 0.001 ? payUi.alloc : defaultMemberAlloc(m);
  setAllocVal("recharge", a.recharge);
  setAllocVal("gift", a.gift);
  document.getElementById("livePayMask").classList.add("is-alloc");
}

function confirmPayAlloc() {
  var r = allocVal("recharge");
  var g = allocVal("gift");
  if (r > PAY_CARD.rechargeAvail) { waterToast("充值扣款不能超过充值余额"); return; }
  if (g > PAY_CARD.giftAvail) { waterToast("赠送扣款不能超过赠送余额"); return; }
  payUi.alloc = { recharge: r, gift: g };
  var mb = memberBox();
  if (mb) setPayBoxVal(mb, r + g);
  document.getElementById("livePayMask").classList.remove("is-alloc");
}

function bindPaySheet() {
  var mask = document.getElementById("livePayMask");
  if (!mask || mask._bound) return;
  mask._bound = true;
  mask.addEventListener("click", function (e) {
    var t = e.target;
    var clr = t.closest("[data-alloc-clear]");
    if (clr) { e.preventDefault(); setAllocVal(clr.getAttribute("data-alloc-clear"), 0); return; }
    if (t.closest("#livePayOk")) { confirmLivePay(); return; }
    if (t.closest("#livePayAllocOk")) { confirmPayAlloc(); return; }
    if (t.classList.contains("alloc-amt")) return;
    var box = t.closest("#paySheetList [data-pay-box]");
    if (!box) return;
    if (t.classList.contains("pay-amt") && box.getAttribute("data-pay-box") !== "member") {
      if (payBoxVal(box) === 0) applyPayBoxFill(box);
      return;
    }
    e.preventDefault();
    onPayBoxTap(box);
  });
  mask.addEventListener("input", function (e) {
    var t = e.target;
    var box = t.closest("[data-pay-box], [data-alloc-box]");
    if (!box) return;
    var n = parseFloat(t.value);
    box.classList.toggle("on", t.value !== "" && t.value !== "." && isFinite(n) && n > 0);
  });
  mask.addEventListener("blur", function (e) {
    var t = e.target;
    if (!t.classList) return;
    var n = parseFloat(String(t.value).replace(/,/g, ""));
    if (!isFinite(n) || n < 0) n = 0;
    if (n > 999999.99) n = 999999.99;
    if (t.classList.contains("pay-amt")) setPayBoxVal(t.closest("[data-pay-box]"), n);
    else if (t.classList.contains("alloc-amt")) setAllocVal(t.id === "payAllocGift" ? "gift" : "recharge", n);
  }, true);
}

function openMask(id) {
  var m = document.getElementById(id);
  if (m) m.classList.add("on");
}

function refreshAll() {
  syncPaysToPayable();
  renderConfirm();
  renderBill();
  renderTips();
}

/* ---- 更换项目：价目表 sheet ---- */
function renderPriceSheet() {
  var body = document.getElementById("livePriceBody");
  if (!body) return;
  var cat = WATER_PRICE[priceUi.tab];
  var groups = ["全部"].concat(cat.groups);
  if (groups.indexOf(priceUi.group) < 0) priceUi.group = "全部";
  var items = cat.items.filter(function (it) { return priceUi.group === "全部" || it.g === priceUi.group; });
  var pick = priceUi.pick;
  var list = items.map(function (it) {
    var on = pick && pick.name === it.name;
    var right = on
      ? '<div class="sp-step"><button type="button" class="sp-step__btn" data-step="-1"' + (pick.qty <= 1 ? " disabled" : "") + ">" + MINUS_SVG +
        '</button><span class="sp-step__qty">' + pick.qty + '</span><button type="button" class="sp-step__btn" data-step="1">' + PLUS_SVG + "</button></div>"
      : '<button type="button" class="v2-add-btn" data-padd aria-label="选择">' + PLUS_SVG + "</button>";
    return '<div class="v2-cat-item' + (on ? " is-picking" : "") + '" data-pname="' + it.name + '" data-pprice="' + it.price + '">' +
      '<div class="v2-cat-main"><div class="v2-cat-info"><div class="v2-cat-name">' + it.name + "</div>" +
      '<div class="v2-cat-price"><span class="yen">¥</span>' + it.price + "</div></div>" +
      '<div class="v2-cat-right">' + right + "</div></div></div>";
  }).join("");
  body.innerHTML =
    '<div class="v2-page-tabs">' +
    '<button type="button" data-ptab="project" class="' + (priceUi.tab === "project" ? "on" : "") + '">项目</button>' +
    '<button type="button" data-ptab="product" class="' + (priceUi.tab === "product" ? "on" : "") + '">产品</button></div>' +
    '<div class="v2-group-bar"><div class="v2-group-seg"><div class="v2-group-scroll">' +
    groups.map(function (g) {
      return '<button type="button" class="v2-group-tab' + (g === priceUi.group ? " on" : "") + '" data-pgroup="' + g + '">' + g + "</button>";
    }).join("") + "</div></div></div>" +
    '<div class="v2-catalog">' + list + "</div>";
  body.querySelectorAll("[data-ptab]").forEach(function (b) {
    b.onclick = function () { priceUi.tab = b.getAttribute("data-ptab"); priceUi.group = "全部"; renderPriceSheet(); };
  });
  body.querySelectorAll("[data-pgroup]").forEach(function (b) {
    b.onclick = function () { priceUi.group = b.getAttribute("data-pgroup"); renderPriceSheet(); };
  });
  body.querySelectorAll(".v2-cat-item").forEach(function (row) {
    row.onclick = function (e) {
      var step = e.target.closest("[data-step]");
      if (step && priceUi.pick) {
        priceUi.pick.qty = Math.max(1, Math.min(99, priceUi.pick.qty + Number(step.getAttribute("data-step"))));
      } else if (!priceUi.pick || priceUi.pick.name !== row.getAttribute("data-pname")) {
        priceUi.pick = { name: row.getAttribute("data-pname"), price: Number(row.getAttribute("data-pprice")), qty: 1 };
      }
      renderPriceSheet();
    };
  });
  var ok = document.getElementById("livePriceOk");
  if (ok) ok.disabled = !priceUi.pick;
}

/** idx = 行号（更换 / 确认项目）；"add" = 添加项目 */
function openPriceSheet(idx) {
  closeSheets();
  var it = idx === "add" ? null : editState.items[idx];
  priceUi = {
    target: idx,
    tab: it ? it.tab : "project",
    // 分类格待确认：直接落到对应分组，方便就近改选
    group: it && it.needConfirm && it.group ? it.group : "全部",
    pick: it ? { name: it.name, price: it.unitPrice, qty: it.qty } : null
  };
  var t = document.getElementById("livePriceTitle");
  if (t) t.textContent = it ? (it.needConfirm ? "确认项目" : "更换项目") : "添加项目";
  renderPriceSheet();
  openMask("livePriceMask");
}

function confirmPriceSheet() {
  var p = priceUi.pick;
  if (!p || !editState) return;
  var tab = priceUi.tab;
  var it;
  if (priceUi.target === "add") {
    it = { paper: "", tab: tab, group: "", paperPrice: null, linePrice: 0, manual: false, needConfirm: false };
    editState.items.push(it);
    // 纸面外新增：整单应付随之加上该项价目价
    if (editState.anchor != null) editState.anchor = r2(editState.anchor + p.price * p.qty);
  } else {
    it = editState.items[priceUi.target];
    // 分类格的纸面金额属于该格，确认具体项目后仍按纸面；普通行换项目则回到价目原价
    if (!it.needConfirm && (it.name !== p.name || it.qty !== p.qty)) it.paperPrice = null;
  }
  it.name = p.name;
  it.tab = tab;
  it.unitPrice = p.price;
  it.qty = p.qty;
  // 新增行固定按价目价，不参与纸面合计分摊
  it.manual = priceUi.target === "add" && editState.anchor != null;
  if (it.manual) it.linePrice = r2(p.price * p.qty);
  it.needConfirm = false;
  rebalance();
  closeSheets();
  waterToast((priceUi.target === "add" ? "已添加 " : "已确认 ") + p.name + (p.qty > 1 ? " ×" + p.qty : "") + "（收银后入词表）");
  refreshAll();
}

function deleteItem(idx) {
  if (!editState || editState.items.length <= 1) return;
  var it = editState.items.splice(idx, 1)[0];
  if (editState.anchor != null) editState.anchor = r2(editState.anchor - it.linePrice);
  rebalance();
  waterToast("已删除 " + it.name);
  refreshAll();
}

/* ---- 修改应付 / 行应付：数字键盘 sheet ---- */
function paintAmt() {
  var n = document.getElementById("liveAmtNum");
  if (n) n.textContent = amtUi.str || "0";
}

/** kind = "payable"（整单应付）| 行号（行应付） */
function openAmtSheet(kind) {
  closeSheets();
  var cur = kind === "payable" ? editState.payable : editState.items[kind].linePrice;
  amtUi = { kind: kind, str: String(Number(cur)) };
  var t = document.getElementById("liveAmtTitle");
  if (t) t.textContent = kind === "payable" ? "修改应付" : "修改行应付";
  paintAmt();
  openMask("liveAmtMask");
}

function onAmtKey(k) {
  var s = amtUi.str;
  if (k === "cancel") { closeSheets(); return; }
  if (k === "ok") {
    var v = r2(s || 0);
    if (!(v > 0)) { waterToast("请输入金额"); return; }
    if (amtUi.kind === "payable" || editState.items.length === 1) {
      // 改整单应付 = 新锚，按行基价重新分摊
      editState.anchor = v;
      editState.items.forEach(function (it) { it.manual = false; });
    } else {
      // 改某一行：同现网，底栏应付 = 各行应付之和；其余行保持当前金额
      editState.items.forEach(function (it) { it.manual = true; });
      editState.items[amtUi.kind].linePrice = v;
      editState.anchor = null;
    }
    rebalance();
    closeSheets();
    refreshAll();
    return;
  }
  if (k === "clear") s = "";
  else if (k === "del") s = s.slice(0, -1);
  else if (k === ".") { if (s.indexOf(".") < 0) s = (s || "0") + "."; }
  else {
    var dot = s.indexOf(".");
    if (dot >= 0 && s.length - dot > 2) return;
    s = s === "0" ? k : s + k;
  }
  amtUi.str = s;
  paintAmt();
}

/* ---- 手工单号 ---- */
function openManualSheet() {
  closeSheets();
  var inp = document.getElementById("liveManualInput");
  if (inp) inp.value = editState.serial || "";
  openMask("liveManualMask");
  if (inp) setTimeout(function () { inp.focus(); }, 50);
}

function confirmManualSheet() {
  var inp = document.getElementById("liveManualInput");
  editState.serial = inp ? inp.value.trim() : editState.serial;
  editState.dupDismissed = false;
  closeSheets();
  refreshAll();
}

/* ---- 开单日期：仅上月 1 日至今天 ---- */
function pad2(n) { return (n < 10 ? "0" : "") + n; }

function dateBounds() {
  var t = TODAY.split("-").map(Number);
  var minY = t[1] === 1 ? t[0] - 1 : t[0];
  var minM = t[1] === 1 ? 12 : t[1] - 1;
  return { min: minY + "-" + pad2(minM) + "-01", max: TODAY, minY: minY, minM: minM, maxY: t[0], maxM: t[1] };
}

function paintDate() {
  var b = dateBounds();
  var grid = document.getElementById("liveDateGrid");
  var mon = document.getElementById("liveDateMonth");
  if (mon) mon.textContent = dateUi.y + "年" + dateUi.m + "月";
  var prev = document.getElementById("liveDatePrev");
  var next = document.getElementById("liveDateNext");
  if (prev) prev.disabled = dateUi.y === b.minY && dateUi.m === b.minM;
  if (next) next.disabled = dateUi.y === b.maxY && dateUi.m === b.maxM;
  if (!grid) return;
  var first = new Date(dateUi.y, dateUi.m - 1, 1).getDay();
  var days = new Date(dateUi.y, dateUi.m, 0).getDate();
  var html = ["日", "一", "二", "三", "四", "五", "六"].map(function (w) { return '<span class="wk">' + w + "</span>"; }).join("");
  for (var i = 0; i < first; i++) html += "<span></span>";
  for (var d = 1; d <= days; d++) {
    var key = dateUi.y + "-" + pad2(dateUi.m) + "-" + pad2(d);
    var dis = key < b.min || key > b.max;
    html += '<button type="button" data-d="' + key + '" class="' + (key === dateUi.sel ? "on" : "") +
      (key === TODAY ? " is-today" : "") + '"' + (dis ? " disabled" : "") + ">" + (key === TODAY ? "今" : d) + "</button>";
  }
  grid.innerHTML = html;
  grid.querySelectorAll("[data-d]").forEach(function (btn) {
    btn.onclick = function () { dateUi.sel = btn.getAttribute("data-d"); paintDate(); };
  });
}

function openDateSheet() {
  closeSheets();
  var b = dateBounds();
  var sel = editState.date && editState.date >= b.min && editState.date <= b.max ? editState.date : TODAY;
  var p = sel.split("-").map(Number);
  dateUi = { y: p[0], m: p[1], sel: sel };
  paintDate();
  openMask("liveDateMask");
}

function shiftDateMonth(delta) {
  var m = dateUi.m + delta;
  var y = dateUi.y;
  if (m < 1) { m = 12; y--; }
  if (m > 12) { m = 1; y++; }
  dateUi.y = y;
  dateUi.m = m;
  paintDate();
}

function confirmDateSheet() {
  editState.date = dateUi.sel;
  editState.dupDismissed = false;
  closeSheets();
  refreshAll();
}

/* ---- 备注 ---- */
function syncRemarkCount() {
  var inp = document.getElementById("liveRemarkInput");
  var c = document.getElementById("liveRemarkCount");
  if (inp && c) c.textContent = inp.value.length + "/100";
}

function openRemarkSheet() {
  closeSheets();
  var inp = document.getElementById("liveRemarkInput");
  if (inp) inp.value = editState.remark || "";
  syncRemarkCount();
  openMask("liveRemarkMask");
}

function confirmRemarkSheet() {
  var inp = document.getElementById("liveRemarkInput");
  editState.remark = inp ? inp.value.trim() : editState.remark;
  closeSheets();
  refreshAll();
}

function bindEditSheets() {
  var on = function (id, fn) { var el = document.getElementById(id); if (el) el.onclick = fn; };
  on("livePriceOk", confirmPriceSheet);
  on("liveManualOk", confirmManualSheet);
  on("liveDateOk", confirmDateSheet);
  on("liveRemarkOk", confirmRemarkSheet);
  on("liveDatePrev", function () { shiftDateMonth(-1); });
  on("liveDateNext", function () { shiftDateMonth(1); });
  var keys = document.getElementById("liveAmtKeys");
  if (keys) keys.onclick = function (e) {
    var k = e.target.closest("[data-k]");
    if (k) onAmtKey(k.getAttribute("data-k"));
  };
  var ri = document.getElementById("liveRemarkInput");
  if (ri) ri.oninput = syncRemarkCount;
  document.querySelectorAll("[data-ws-close]").forEach(function (b) { b.onclick = closeSheets; });
}

function waterPickBack() {
  waterShow("confirm");
}
window.waterPickBack = waterPickBack;

function waterPickGuest(g) {
  window.waterOnCustPick("water-cust-pick", {
    kind: "guest",
    gender: g,
    name: g === "male" ? "男散客" : "女散客"
  });
}
window.waterPickGuest = waterPickGuest;

function waterPickMember(name, card, phone, vip) {
  window.waterOnCustPick("water-cust-pick", {
    kind: "member",
    name: name,
    card: card || "",
    phone: phone || "",
    vip: !!vip
  });
}
window.waterPickMember = waterPickMember;

window.waterOnCustPick = function (type, payload) {
  payload = payload || {};
  if (type === "water-cust-back") {
    waterShow("confirm");
    return;
  }
  if (type !== "water-cust-pick" || !editState) return;
  if (payload.kind === "guest") {
    editState.member = null;
    editState.isGuest = true;
    editState.gender = payload.gender === "male" ? "男" : "女";
    var hadMember = editState.pays.some(function (p) { return p.id === "member"; });
    if (hadMember) {
      editState.pays = editState.pays.filter(function (p) { return p.id !== "member"; });
      if (editState.pays.length) editState.payNeedConfirm = true;
    }
  } else {
    editState.member = {
      id: "live-" + (payload.card || payload.name),
      name: payload.name,
      card: payload.card || editState.cardNo || "",
      phone: payload.phone || "",
      vip: !!payload.vip
    };
    editState.isGuest = false;
    var hasMemberPay = editState.pays.some(function (p) { return p.id === "member"; });
    if (editState.pendingMemberPay && !hasMemberPay) {
      // 纸面「消卡」金额：选到会员后并入组合支付
      var cm = r2(editState.pendingMemberPay);
      editState.pays.unshift({ id: "member", amount: cm, alloc: defaultMemberAlloc(cm) });
    } else if ((editState.needMember || editState.member.card) && !editState.pays.length) {
      // 会员路径且纸面无支付：默认会员卡支付应付全额（次卡扣次 / 储值扣金）
      var amt = r2(editState.payable);
      editState.pays = [{ id: "member", amount: amt, alloc: defaultMemberAlloc(amt) }];
      editState.paysFor = amt;
    }
  }
  waterShow("confirm");
  renderBill();
  waterToast(payload.kind === "guest" ? payload.name : ("已选 " + payload.name));
};

function bindPickCustSearch() {
  var root = document.getElementById("pickCust");
  if (!root) return;
  var inp = root.querySelector("[data-pick-search]");
  var list = root.querySelector(".pick-list");
  var cancel = root.querySelector("[data-pick-search-cancel]");
  if (!inp || !list) return;
  function apply() {
    var q = (inp.value || "").trim();
    list.classList.toggle("is-searching", !!q);
    list.querySelectorAll(".pick-row").forEach(function (row) {
      if (row.closest("[data-add-wrap]") || row.getAttribute("data-s4-guest") != null) return;
      var t = row.textContent || "";
      row.style.display = !q || t.indexOf(q) >= 0 ? "" : "none";
    });
  }
  inp.addEventListener("input", apply);
  if (cancel) cancel.onclick = function () { inp.value = ""; apply(); inp.blur(); };
}

function showStationDlgIfNeeded() {
  var s = currentSample();
  var combo = stationComboKey(s);
  var dlg = document.getElementById("stationDlg");
  if (!dlg) return false;
  if (!SHOP_STATION_ENABLED) {
    closeStationDlg();
    return false;
  }
  var shopNames = document.getElementById("stationShopNames");
  if (shopNames) shopNames.textContent = LIVE_STATIONS.join(" / ");
  if (getStationDecision(combo)) {
    closeStationDlg();
    return false;
  }
  var names = document.getElementById("stationNames");
  if (names) names.textContent = (s.rolesPrinted || []).join(" · ");
  dlg.classList.add("on");
  stationAskPending = true;
  return true;
}

function renderConfirm() {
  var body = document.getElementById("confirmBody");
  var btn = document.getElementById("btnToBill2");
  if (!body || !editState) return;
  var miss = missingRequired();

  var cust;
  if (editState.member) {
    cust = '<button type="button" class="wcard has-member" data-act="member">' +
      '<span class="wav"><img src="_live/billing-assets/avatar_female3.png" alt="" /></span>' +
      '<span class="wmain"><span class="wt">' + editState.member.name +
      (editState.member.vip !== false ? '<span class="wvip">◆VIP</span>' : "") + "</span>" +
      '<span class="ws">卡号 ' + editState.member.card + "</span></span>" +
      '<span class="wbtn line">更换</span></button>';
  } else if (editState.needMember) {
    cust = '<button type="button" class="wcard is-need" data-act="member">' +
      '<span class="wav"><img src="_live/billing-assets/avatar_default.svg" alt="" /></span>' +
      '<span class="wmain"><span class="wt">选择会员</span>' +
      '<span class="ws">' + (editState.hasCard ? "纸面卡号 " + editState.cardNo : "纸面圈选会员") + " · 匹配后才能结算</span></span>" +
      '<span class="wbtn solid">去选择</span></button>';
  } else {
    cust = '<button type="button" class="wcard" data-act="member">' +
      '<span class="wav"><img src="_live/billing-assets/avatar_default.svg" alt="" /></span>' +
      '<span class="wmain"><span class="wt">散客</span><span class="ws">无卡号</span></span>' +
      '<span class="wbtn line">选择顾客</span></button>';
  }

  var roleHtml = editState.roles.map(function (r, idx) {
    // 空岗（无纸面、未选人、非必填）隐藏，避免「技师 —」占位干扰
    if (!isRoleVisible(r)) return "";
    var val = r.staffName
      ? '<span class="ap-wrap' + (r.appoint ? " on" : "") + '" data-ap-ri="' + idx + '">' +
        '<span class="ap-lab">' + (r.appoint ? "指定" : "非指定") + "</span>" +
        '<span class="ap-sw" role="switch" aria-checked="' + (r.appoint ? "true" : "false") + '" aria-label="是否指定"></span></span>' +
        r.staffName
      : needMark("待选择");
    var rawHint = r.raw
      ? ' <span class="raw-mini">纸面：' + r.raw + "</span>"
      : "";
    return '<button type="button" class="co-row edit-row" data-act="staff" data-ri="' + idx + '">' +
      '<span class="lbl">' + r.label + rawHint +
      '</span><span class="val">' + val + ' <span class="chev">›</span></span></button>';
  }).join("");
  var freeRoles = editState.roles.filter(function (r) { return !isRoleVisible(r); }).length;
  if (freeRoles) {
    roleHtml += '<button type="button" class="co-row edit-row add-row" data-act="addStaff">' +
      '<span class="lbl"><span class="add-ico">+</span>添加员工</span><span class="val"><span class="chev">›</span></span></button>';
  }

  var dupHtml = billedSerials[editState.serial + "|" + editState.date] && !editState.dupDismissed
    ? '<div class="dup-hint">该水单可能已开单（手工单号 ' + editState.serial + '）' +
      '<span class="dup-acts"><button type="button" data-act="dupView">查看</button>' +
      '<button type="button" data-act="dupGo">继续开单</button></span></div>'
    : "";
  var multi = editState.items.length > 1;
  var itemsHtml = editState.items.map(function (it, i) {
    var orig = r2(it.unitPrice * it.qty);
    var priceSub = orig !== r2(it.linePrice)
      ? ' <span class="raw-mini">原价 ¥' + orig.toFixed(2) + "</span>"
      : "";
    var isProd = it.tab === "product";
    var tag = isProd ? "产" : "项";
    var right = it.needConfirm ? needMark("请确认") + ' <span class="chev">›</span>' : '<span class="chev">›</span>';
    var del = multi ? '<span class="it-del" data-del-ii="' + i + '" role="button" aria-label="删除">' + TRASH_SVG + "</span>" : "";
    return '<div class="co-card' + (it.needConfirm ? " is-need" : "") + '">' +
      '<button type="button" class="co-top edit-row" data-act="project" data-ii="' + i + '">' +
      '<div class="co-thumb-mini">' + tag + "</div>" +
      '<div class="co-info-mini"><div class="co-nm-mini"><span class="co-tag-mini' + (isProd ? " prod" : "") + '">' + tag + '</span><span class="co-name">' +
      it.name + "</span>" + (it.qty > 1 ? '<span class="qty-mini">×' + it.qty + "</span>" : "") + "</div>" +
      '<div class="co-price-mini">¥' + Number(it.unitPrice).toFixed(2) + "</div>" +
      (it.needConfirm ? '<div class="raw-mini it-paper">纸面：' + it.paper + "</div>" : "") + "</div>" +
      del + right + "</button>" +
      (multi ? "" : roleHtml) +
      '<button type="button" class="co-row edit-row" data-act="linePrice" data-ii="' + i + '">' +
      '<span class="lbl">行应付' + priceSub + '</span><span class="val">¥' +
      Number(it.linePrice).toFixed(2) + " ›</span></button></div>";
  }).join("");
  var addItemHtml = '<div class="co-card"><button type="button" class="co-row edit-row add-row" data-act="addItem">' +
    '<span class="lbl"><span class="add-ico">+</span>添加项目</span><span class="val"><span class="chev">›</span></span></button></div>';
  var staffCard = multi
    ? '<div class="co-card"><div class="co-sec-lab">服务员工 · 应用于全部项目</div>' + roleHtml + "</div>"
    : "";

  body.innerHTML =
    dupHtml +
    cust +
    '<button type="button" class="pay-card edit-pay" data-act="payable"><span class="k">应付</span>' +
    '<span class="v">¥' + Number(editState.payable).toFixed(2) + '</span><span class="chev pay-chev">›</span></button>' +
    itemsHtml + addItemHtml + staffCard +
    '<div class="co-card">' +
    '<button type="button" class="co-row edit-row" data-act="pay">' +
    '<span class="lbl">支付</span><span class="val' + (editState.pays.length > 1 ? " wrap" : "") + '">' +
    (editState.pays.length
      ? (editState.payNeedConfirm ? needMark("请确认") + " " : "") + payText(editState.pays)
      : needMark("请选择")) +
    " ›</span></button>" +
    '<button type="button" class="co-row edit-row" data-act="manual">' +
    '<span class="lbl">手工单号</span><span class="val">' + (editState.serial || "—") +
    " ›</span></button>" +
    '<button type="button" class="co-row edit-row" data-act="date">' +
    '<span class="lbl">开单日期</span><span class="val">' + (editState.date || "今天") +
    " ›</span></button>" +
    '<button type="button" class="co-row edit-row" data-act="remark">' +
    '<span class="lbl">备注</span><span class="val wrap">' + (editState.remark || '<span class="muted">选填</span>') +
    " ›</span></button></div>";

  body.querySelectorAll("[data-ap-ri]").forEach(function (sw) {
    sw.onclick = function (e) {
      e.preventDefault();
      e.stopPropagation();
      var r = editState.roles[Number(sw.getAttribute("data-ap-ri"))];
      if (!r) return;
      r.appoint = !r.appoint;
      renderConfirm();
      renderBill();
    };
  });

  body.querySelectorAll("[data-del-ii]").forEach(function (d) {
    d.onclick = function (e) {
      e.preventDefault();
      e.stopPropagation();
      deleteItem(Number(d.getAttribute("data-del-ii")));
    };
  });

  body.querySelectorAll("[data-act]").forEach(function (el) {
    el.onclick = function () {
      var act = el.getAttribute("data-act");
      if (act === "member") {
        waterShow("pickCust");
      } else if (act === "staff") {
        openLiveStaff(Number(el.getAttribute("data-ri")));
      } else if (act === "pay") {
        openLivePay();
      } else if (act === "addStaff") {
        var first = editState.roles.findIndex(function (r) { return !isRoleVisible(r); });
        if (first >= 0) openLiveStaff(first, { add: true });
      } else if (act === "project") {
        openPriceSheet(Number(el.getAttribute("data-ii")));
      } else if (act === "addItem") {
        openPriceSheet("add");
      } else if (act === "payable") {
        openAmtSheet("payable");
      } else if (act === "linePrice") {
        openAmtSheet(Number(el.getAttribute("data-ii")));
      } else if (act === "manual") {
        openManualSheet();
      } else if (act === "date") {
        openDateSheet();
      } else if (act === "remark") {
        openRemarkSheet();
      } else if (act === "dupView") {
        waterToast("现网：打开订单流水，按手工单号 " + editState.serial + " 查询");
      } else if (act === "dupGo") {
        editState.dupDismissed = true;
        renderConfirm();
      }
    };
  });

  if (btn) {
    btn.disabled = miss.length > 0;
    btn.textContent = miss.length ? "请补齐必填项" : "去结算";
  }
}

function renderBill() {
  if (!editState) return;
  var s6 = document.getElementById("s6");
  var isMember = !!editState.member;
  if (s6) {
    s6.classList.toggle("cust-member", isMember);
    s6.classList.toggle("cust-guest", !isMember);
  }
  var nameEl = document.getElementById("billName");
  var sub = document.getElementById("billSub");
  var av = document.getElementById("billAvatar");
  var vip = document.getElementById("billVip");
  var guestCard = document.getElementById("billGuest");
  if (isMember) {
    if (nameEl) nameEl.textContent = editState.member.name;
    if (vip) vip.style.display = "";
    if (sub) sub.textContent = "上次到店2026-08-15";
    if (av) av.src = "_live/billing-assets/avatar_female3.png";
    var cn = document.getElementById("billCardNum");
    if (cn) cn.textContent = "1";
  } else if (guestCard) {
    var g = editState.gender === "男" ? "male" : (editState.gender === "女" ? "female" : "default");
    guestCard.setAttribute("data-g", g);
  }
  var staffTxt = editState.roles
    .filter(function (r) { return r.staffName; })
    .map(function (r) { return r.staffName; })
    .join(" · ") || "请选择";
  var set = function (id, text) {
    var el = document.getElementById(id);
    if (el) el.textContent = text;
  };
  renderBillItems(staffTxt);
  set("billManual", editState.serial || "—");
  set("billDate", (editState.date || "").replace(/^\d{4}-/, "").replace("-", ".") || "今天");
  set("billPayWay", editState.pays.length ? payText(editState.pays) : "请选择");
  var payWay = document.getElementById("billPayWay");
  if (payWay) payWay.style.color = editState.pays.length ? "#333" : "#929292";
  set("billRemark", editState.remark || "—");
  set("coPay", Number(editState.payable).toFixed(2));
  // 行价 ≠ 整单应付锚时，结算页明示（不叠算优惠）
  var hint = document.getElementById("billAnchorHint");
  if (hint) {
    var anchor = editState.anchor;
    var orig = r2(editState.items.reduce(function (a, it) { return a + it.unitPrice * it.qty; }, 0));
    var show = anchor != null && r2(anchor) !== orig;
    hint.hidden = !show;
    if (show) {
      hint.textContent = "已按纸单合计/收银 ¥" + Number(anchor).toFixed(2) +
        " 改价（原价" + (editState.items.length > 1 ? "合计" : "") + " ¥" + orig.toFixed(2) + "，纸面折扣不叠算，不套会员价）";
    }
  }
}

var billItemTpl = null;

/** 结算页项目区：按识别结果逐行克隆现网 co-item（每行服务员工 = 纸面员工） */
function renderBillItems(staffTxt) {
  var wrap = document.getElementById("coItems");
  if (!wrap) return;
  if (!billItemTpl) {
    var first = document.getElementById("billItem0");
    if (!first) return;
    billItemTpl = first.cloneNode(true);
  }
  wrap.querySelectorAll(".co-item").forEach(function (el) { el.remove(); });
  var anchorEl = wrap.firstChild;
  editState.items.forEach(function (it, i) {
    var el = billItemTpl.cloneNode(true);
    el.id = "billItem" + i;
    el.querySelectorAll("[id]").forEach(function (n) { n.id = n.id + (i ? "_" + i : ""); });
    var isProd = it.tab === "product";
    var q = function (sel) { return el.querySelector(sel); };
    if (q(".co-name")) q(".co-name").textContent = it.name + (it.qty > 1 ? " ×" + it.qty : "");
    if (q(".co-price")) q(".co-price").textContent = "¥" + Number(it.unitPrice).toFixed(2);
    if (q(".co-tag")) {
      q(".co-tag").textContent = isProd ? "产" : "项";
      q(".co-tag").classList.toggle("proj", !isProd);
      q(".co-tag").classList.toggle("prod", isProd);
    }
    if (q(".co-thumb-ph")) q(".co-thumb-ph").textContent = isProd ? "产" : "项";
    if (q(".co-staff-row .val")) q(".co-staff-row .val").textContent = staffTxt;
    if (q(".co-sum-row .num")) q(".co-sum-row .num").textContent = Number(it.linePrice).toFixed(2);
    wrap.insertBefore(el, anchorEl);
  });
}

function setSample(id, opts) {
  opts = opts || {};
  if (!WATER_SAMPLES[id]) return;
  waterSampleId = id;
  var s = currentSample();
  editState = buildEditState(s);
  if (editState.stationMode) applyStationMode(editState.stationMode);
  var bj = document.getElementById("btnSampleJjf");
  var bg = document.getElementById("btnSampleGms");
  if (bj) bj.classList.toggle("sample-on", id === "jjf");
  if (bg) bg.classList.toggle("sample-on", id === "gms");
  var bh = document.getElementById("btnSampleHjz");
  if (bh) bh.classList.toggle("sample-on", id === "hjz");
  var img = document.getElementById("scanImg");
  var thumb = document.getElementById("recogThumb");
  if (img) img.src = s.photo;
  if (thumb) thumb.src = s.photo;
  renderConfirm();
  renderBill();
  renderTips();
  if (!opts.silent) waterToast("样本：" + s.label);
}

function clearAutoWater() {
  clearTimeout(autoWaterTimer);
  autoWaterTimer = null;
}

function armAutoWaterRecog() {
  clearAutoWater();
  if (detectKind !== "water") return;
  autoWaterTimer = setTimeout(function () {
    var cam = document.getElementById("cam");
    if (detectKind === "water" && cam && cam.classList.contains("on")) {
      waterShow("recog");
    }
  }, 900);
}

function setDetect(kind, opts) {
  opts = opts || {};
  detectKind = kind;
  clearAutoWater();
  var pill = document.getElementById("detectPill");
  var tip = document.getElementById("scanTip");
  var frame = document.getElementById("scanFrame");
  var img = document.getElementById("scanImg");
  if (!pill) return;
  pill.classList.remove("qr", "unk");
  frame.classList.toggle("is-water", kind === "water");
  if (kind === "water") {
    pill.textContent = "已识别：纸质水单";
    tip.innerHTML = "将整张水单放入框内<br>即可自动识别";
    img.style.display = "block";
    if (!opts.skipAuto) armAutoWaterRecog();
  } else if (kind === "qr") {
    pill.textContent = "已识别：核销码";
    pill.classList.add("qr");
    tip.innerHTML = "将顾客券码放入框内<br>即可自动识别";
    img.style.display = "none";
    frame.classList.remove("is-water");
  } else {
    pill.textContent = "无法确定类型";
    pill.classList.add("unk");
    tip.innerHTML = "请调整角度，或选择一次类型";
  }
}

function waterShow(id) {
  clearAutoWater();
  closeSheets();
  currentFlowScreen = id === "unknown" ? "unknown" : id;
  var unk = document.getElementById("unkSheet");
  if (unk) unk.classList.remove("on");
  var stationDlg = document.getElementById("stationDlg");
  if (id !== "confirm" && stationDlg) stationDlg.classList.remove("on");

  document.querySelectorAll("#phone > .screen").forEach(function (el) {
    el.classList.toggle("on", el.id === id);
  });
  document.querySelectorAll(".side button[data-go]").forEach(function (b) {
    b.classList.toggle("on", b.getAttribute("data-go") === id);
  });
  if (id === "cam") {
    var kind = detectKind === "unk" ? "water" : detectKind;
    setDetect(kind);
  }
  if (id === "unknown") {
    document.getElementById("cam").classList.add("on");
    setDetect("unk");
    document.getElementById("unkSheet").classList.add("on");
    document.querySelectorAll(".side button[data-go]").forEach(function (b) {
      b.classList.toggle("on", b.getAttribute("data-go") === "unknown");
    });
  }
  if (id === "recog") {
    clearTimeout(recogTimer);
    recogTimer = setTimeout(function () { waterShow("confirm"); }, 1100);
  }
  if (id === "confirm") {
    if (!editState) editState = buildEditState(currentSample());
    renderConfirm();
    showStationDlgIfNeeded();
  }
  if (id === "bill2") renderBill();
  renderTips();
}
window.waterShow = waterShow;

document.querySelectorAll("[data-go]").forEach(function (el) {
  el.addEventListener("click", function () { waterShow(el.getAttribute("data-go")); });
});

var btnJjf = document.getElementById("btnSampleJjf");
var btnGms = document.getElementById("btnSampleGms");
if (btnJjf) btnJjf.onclick = function () { setSample("jjf"); };
if (btnGms) btnGms.onclick = function () { setSample("gms"); };
var btnHjz = document.getElementById("btnSampleHjz");
if (btnHjz) btnHjz.onclick = function () { setSample("hjz"); };

document.getElementById("btnSimWater").onclick = function () {
  waterShow("cam");
  setDetect("water");
};
document.getElementById("btnSimQr").onclick = function () {
  clearAutoWater();
  waterShow("cam");
  setDetect("qr");
};
document.getElementById("btnSimUnk").onclick = function () {
  clearAutoWater();
  waterShow("unknown");
};
document.getElementById("btnShot").onclick = function () {
  clearAutoWater();
  if (!document.getElementById("cam").classList.contains("on")) {
    waterShow("cam");
    setDetect(detectKind === "unk" ? "unk" : detectKind, { skipAuto: true });
  }
  if (detectKind === "unk") {
    document.getElementById("unkSheet").classList.add("on");
    return;
  }
  if (detectKind === "qr") { waterShow("verify"); return; }
  waterShow("recog");
};
var btnCamShot = document.getElementById("btnCamShot");
if (btnCamShot) btnCamShot.onclick = function () {
  // 常驻快门兜底：自动判定未完成也可直接按水单拍摄识别
  clearAutoWater();
  setDetect("water", { skipAuto: true });
  waterShow("recog");
};
document.getElementById("btnHand").onclick = function () { waterToast("现网：手动输入券号"); };
document.getElementById("pickWater").onclick = function () {
  document.getElementById("unkSheet").classList.remove("on");
  setDetect("water");
  waterShow("recog");
};
document.getElementById("pickQr").onclick = function () {
  document.getElementById("unkSheet").classList.remove("on");
  setDetect("qr");
  waterShow("verify");
};
document.getElementById("unkSheet").onclick = function (e) {
  if (e.target.id === "unkSheet") e.target.classList.remove("on");
};
document.getElementById("btnVerifyOk").onclick = function () {
  waterToast("核销成功");
  waterShow("home");
};

document.getElementById("btnToBill2").onclick = function () {
  var miss = missingRequired();
  if (miss.length) {
    waterToast(miss[0]);
    return;
  }
  renderBill();
  waterShow("bill2");
};

/** 收银成功（createReceipt 返回成功）后：写词表 + 记防重 */
window.waterOnPaid = function () {
  if (editState && editState.serial) billedSerials[editState.serial + "|" + editState.date] = true;
  waterToast("结账成功 · 词表已静默更新");
  editState = null;
};

EDIT_MASKS.forEach(function (id) {
  var el = document.getElementById(id);
  if (!el) return;
  el.onclick = function (e) {
    if (e.target.id !== id) return;
    // 分配页点遮罩：放弃未确认的分配，回到支付列表
    if (el.classList.contains("is-alloc")) el.classList.remove("is-alloc");
    else closeSheets();
  };
});
bindEditSheets();
bindPaySheet();
bindPickCustSearch();

// 捕获阶段委托：不依赖初始化时机；先关弹窗再写存储，避免 file:// localStorage 抛错卡住
document.addEventListener("click", function (e) {
  var t = e.target && e.target.closest ? e.target.closest("#btnStationOk, #btnStationNo") : null;
  if (!t) return;
  e.preventDefault();
  e.stopPropagation();
  applyStationChoice(t.id === "btnStationOk" ? "mapped" : "sequential");
}, true);

setSample("jjf", { silent: true });
