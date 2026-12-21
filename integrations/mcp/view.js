"use strict";
const $ = id => document.getElementById(id);
let ready = false, data = null, boundInboundOrigin = null, parentOrigin = "*";
function send(message) { if (parent !== window) parent.postMessage({jsonrpc:"2.0", ...message}, parentOrigin); }
function node(tag, value, cls) { const el = document.createElement(tag); if (cls) el.className = cls; el.textContent = value; return el; }
const copy = {
  "language": [
    "Language",
    "زبان",
    "اللغة",
    "语言",
    "भाषा"
  ],
  "snapshot": [
    "Meeting snapshot",
    "نمای جلسه",
    "لقطة الاجتماع",
    "会议快照",
    "बैठक स्नैपशॉट"
  ],
  "plan": [
    "Review plan",
    "برنامه بازبینی",
    "خطة المراجعة",
    "审查计划",
    "समीक्षा योजना"
  ],
  "report": [
    "Meeting evidence",
    "شواهد جلسه",
    "أدلة الاجتماع",
    "会议证据",
    "बैठक साक्ष्य"
  ],
  "waiting": [
    "Waiting for a supplied tool result. No live execution.",
    "در انتظار نتیجه ارائه‌شده ابزار. اجرای زنده انجام نمی‌شود.",
    "بانتظار نتيجة الأداة المقدمة. لا تنفيذ مباشر.",
    "等待提供的工具结果。不会实时执行。",
    "प्रदत्त टूल परिणाम की प्रतीक्षा। कोई लाइव निष्पादन नहीं।"
  ],
  "invalid": [
    "No validated snapshot received. Use the text response.",
    "نمای معتبر دریافت نشد. از پاسخ متنی استفاده کنید.",
    "لم تُستلم لقطة صالحة. استخدم الرد النصي.",
    "未收到有效快照。请使用文本答复。",
    "वैध स्नैपशॉट प्राप्त नहीं हुआ। पाठ उत्तर देखें।"
  ],
  "error": [
    "Invalid supplied result. Use the text response.",
    "نتیجه نامعتبر است. از پاسخ متنی استفاده کنید.",
    "النتيجة المقدمة غير صالحة. استخدم الرد النصي.",
    "提供的结果无效。请使用文本答复。",
    "प्रदत्त परिणाम अमान्य है। पाठ उत्तर देखें।"
  ],
  "plan_only": [
    "Planning only. No execution or model calls.",
    "فقط برنامه‌ریزی؛ بدون اجرا یا فراخوانی مدل.",
    "تخطيط فقط؛ لا تنفيذ أو استدعاء نموذج.",
    "仅规划，不执行或调用模型。",
    "केवल योजना; कोई निष्पादन या मॉडल कॉल नहीं।"
  ],
  "synthetic": [
    "Synthetic example. No real meeting evidence.",
    "نمونه ساختگی؛ فاقد شواهد واقعی جلسه.",
    "مثال اصطناعي؛ لا أدلة اجتماع حقيقية.",
    "合成示例，无真实会议证据。",
    "कृत्रिम उदाहरण; वास्तविक बैठक साक्ष्य नहीं।"
  ],
  "host_reported": [
    "Host-supplied snapshot, not independently verified. Not live telemetry.",
    "نمای ارائه‌شده از میزبان؛ تأیید مستقل نشده و پایش زنده نیست.",
    "لقطة مقدمة من المضيف، لم تُتحقق استقلالًا وليست رصدًا مباشرًا.",
    "由宿主提供的快照，未经独立验证，并非实时监控。",
    "होस्ट द्वारा प्रदत्त स्नैपशॉट, स्वतंत्र सत्यापन नहीं। लाइव टेलीमेट्री नहीं।"
  ],
  "coverage": [
    "Coverage",
    "پوشش",
    "التغطية",
    "覆盖范围",
    "कवरेज"
  ],
  "opinions": [
    "Recorded opinions",
    "نظرهای ثبت‌شده",
    "الآراء المسجلة",
    "记录的意见",
    "दर्ज राय"
  ],
  "literal": [
    "Original role IDs and opinion text are preserved.",
    "شناسه اصلی نقش‌ها و متن نظرها حفظ می‌شود.",
    "تُحفظ معرفات الأدوار ونصوص الآراء الأصلية.",
    "保留原始角色 ID 和意见文本。",
    "मूल भूमिका ID और राय का पाठ सुरक्षित रखा गया है।"
  ],
  "usage": [
    "Reported token usage",
    "مصرف توکن گزارش‌شده",
    "استخدام الرموز المبلغ عنه",
    "报告的令牌用量",
    "रिपोर्टेड टोकन उपयोग"
  ],
  "usage_help": [
    "Only supplied counters; unknown values are not zero. Not an all-attempted total.",
    "فقط شمارنده‌های ارائه‌شده؛ نامشخص صفر نیست. مجموع همه تلاش‌ها محسوب نمی‌شود.",
    "العدادات المقدمة فقط؛ المجهول ليس صفرًا. ليست إجمالي جميع المحاولات.",
    "仅显示提供的计数，未知不等于零，也不是所有尝试的总计。",
    "केवल प्रदत्त काउंटर; अज्ञात शून्य नहीं है। यह सभी प्रयासों का योग नहीं।"
  ],
  "roster": [
    "Roster",
    "فهرست نقش‌ها",
    "قائمة الأدوار",
    "角色名单",
    "भूमिका सूची"
  ],
  "filter": [
    "Filter by role or state",
    "فیلتر بر اساس نقش یا وضعیت",
    "تصفية حسب الدور أو الحالة",
    "按角色或状态筛选",
    "भूमिका या स्थिति से फ़िल्टर"
  ],
  "search": [
    "Search roster",
    "جستجوی فهرست نقش‌ها",
    "البحث في الأدوار",
    "搜索角色名单",
    "भूमिका सूची खोजें"
  ],
  "budget": [
    "Budget and selection guidance",
    "راهنمای بودجه و انتخاب",
    "إرشادات الميزانية والاختيار",
    "预算与选择指导",
    "बजट और चयन मार्गदर्शन"
  ],
  "unknown": [
    "unknown",
    "نامشخص",
    "غير معروف",
    "未知",
    "अज्ञात"
  ],
  "total": [
    "Total",
    "کل",
    "الإجمالي",
    "总数",
    "कुल"
  ],
  "planned": [
    "Planned",
    "برنامه‌ریزی‌شده",
    "مخطط",
    "已计划",
    "नियोजित"
  ],
  "recorded": [
    "Recorded",
    "ثبت‌شده",
    "مسجل",
    "已记录",
    "दर्ज"
  ],
  "received": [
    "Received",
    "دریافت‌شده",
    "مستلم",
    "已收到",
    "प्राप्त"
  ],
  "failed": [
    "Failed",
    "ناموفق",
    "فاشل",
    "失败",
    "असफल"
  ],
  "not_recorded": [
    "Not recorded",
    "ثبت‌نشده",
    "غير مسجل",
    "未记录",
    "दर्ज नहीं"
  ],
  "enabled": [
    "Enabled",
    "فعال",
    "مفعّل",
    "已启用",
    "सक्रिय"
  ],
  "disabled": [
    "Disabled",
    "غیرفعال",
    "معطّل",
    "已禁用",
    "निष्क्रिय"
  ],
  "not_applicable": [
    "Not applicable",
    "نامرتبط",
    "غير منطبق",
    "不适用",
    "लागू नहीं"
  ],
  "unavailable": [
    "Unavailable",
    "ناموجود",
    "غير متاح",
    "不可用",
    "अनुपलब्ध"
  ],
  "budget_deferred": [
    "Deferred by budget",
    "معوق بودجه",
    "مؤجل للميزانية",
    "预算延后",
    "बजट स्थगित"
  ],
  "max_participants": [
    "Participant ceiling",
    "سقف شرکت‌کننده",
    "حد المشاركين",
    "参与者上限",
    "भागीदार सीमा"
  ],
  "max_opinion_words": [
    "Words per opinion ceiling",
    "سقف کلمه هر نظر",
    "حد الكلمات للرأي",
    "每条意见字数上限",
    "प्रति राय शब्द सीमा"
  ],
  "challenge_rounds": [
    "Challenge rounds ceiling",
    "سقف دورهای نقد",
    "حد جولات النقد",
    "评议轮次上限",
    "समीक्षा चरण सीमा"
  ],
  "planned_initial_calls": [
    "Planned initial calls",
    "فراخوانی اولیه برنامه‌ریزی‌شده",
    "الاستدعاءات الأولية المخططة",
    "计划初次调用",
    "नियोजित आरंभिक कॉल"
  ],
  "max_challenge_calls": [
    "Challenge calls ceiling",
    "سقف فراخوانی نقد",
    "حد استدعاءات النقد",
    "评议调用上限",
    "समीक्षा कॉल सीमा"
  ],
  "max_specialist_calls": [
    "Specialist calls ceiling",
    "سقف فراخوانی متخصص",
    "حد استدعاءات المتخصصين",
    "专家调用上限",
    "विशेषज्ञ कॉल सीमा"
  ],
  "initial_opinion_word_cap_guidance": [
    "Initial opinion word guidance",
    "راهنمای کلمات نظر اولیه",
    "إرشاد كلمات الرأي الأولي",
    "初次意见字数指导",
    "आरंभिक राय शब्द मार्गदर्शन"
  ],
  "no_initial": [
    "No recorded initial response",
    "فاقد پاسخ اولیه ثبت‌شده",
    "لا رد أولي مسجل",
    "无初次答复记录",
    "आरंभिक उत्तर दर्ज नहीं"
  ],
  "no_match": [
    "No matching roles.",
    "نقش منطبق پیدا نشد.",
    "لا أدوار مطابقة.",
    "无匹配角色。",
    "कोई मिलती भूमिका नहीं।"
  ],
  "no_opinions": [
    "No recorded opinions.",
    "نظر ثبت‌شده‌ای وجود ندارد.",
    "لا آراء مسجلة.",
    "无意见记录。",
    "कोई राय दर्ज नहीं।"
  ],
  "no_text": [
    "No text supplied.",
    "متنی ارائه نشده است.",
    "لم يقدم نص.",
    "未提供文本。",
    "पाठ उपलब्ध नहीं।"
  ],
  "supplied_counters": [
    "Supplied counters:",
    "شمارنده‌های ارائه‌شده:",
    "العدادات المقدمة:",
    "提供的计数：",
    "प्रदत्त काउंटर:"
  ],
  "input_tokens": [
    "Input tokens",
    "توکن ورودی",
    "رموز الإدخال",
    "输入令牌",
    "इनपुट टोकन"
  ],
  "output_tokens": [
    "Output tokens",
    "توکن خروجی",
    "رموز الإخراج",
    "输出令牌",
    "आउटपुट टोकन"
  ],
  "total_tokens": [
    "Total tokens",
    "کل توکن",
    "إجمالي الرموز",
    "令牌总数",
    "कुल टोकन"
  ],
  "known": [
    "Known subtotal:",
    "مجموع جزئی مشخص:",
    "المجموع الجزئي المعروف:",
    "已知小计：",
    "ज्ञात उप-योग:"
  ],
  "across": [
    "Records with counters:",
    "سوابق دارای شمارنده:",
    "سجلات بها عدادات:",
    "含计数的记录：",
    "काउंटर वाले रिकॉर्ड:"
  ],
  "all_recorded": [
    "All-recorded total:",
    "کل سوابق ثبت‌شده:",
    "إجمالي السجلات المسجلة:",
    "所有已记录总计：",
    "सभी दर्ज रिकॉर्ड का योग:"
  ],
  "ok": [
    "Response recorded",
    "پاسخ ثبت‌شده",
    "رد مسجل",
    "已记录答复",
    "उत्तर दर्ज"
  ]
};

const languages = ["en","fa","ar","zh-CN","hi"];
let language = "en", noticeState = "waiting";
const t = key => Object.hasOwn(copy, key) ? copy[key][languages.indexOf(language)] : String(key);
const amount = value => value == null ? t("unknown") : String(value);
function resize() {
  if (ready) send({method:"ui/notifications/size-changed",params:{width:document.documentElement.scrollWidth,height:document.documentElement.scrollHeight}});
}
function metricList(target, object) {
  target.replaceChildren();
  for (const [key, value] of Object.entries(object)) {
    const box = node("div", "", "metric");
    box.append(node("small", t(key)), node("strong", amount(value)));
    target.append(box);
  }
}
function roster() {
  if (!data) return;
  const query = $("filter").value.toLowerCase();
  $("roster").replaceChildren();
  for (const row of data.roster) {
    const state = t(row.state) + " · " + (row.recorded_status ? t(row.recorded_status) : t("no_initial"));
    if (!String(row.role + " " + row.state + " " + (row.recorded_status || "") + " " + state).toLowerCase().includes(query)) continue;
    const box = node("div", "", "seat");
    const role=node("span", row.role); role.dir="ltr";
    box.append(role, node("span", state));
    $("roster").append(box);
  }
  if (!$("roster").childElementCount) $("roster").append(node("p", t("no_match")));
}
function localize() {
  document.documentElement.lang = language;
  document.documentElement.dir = ["fa","ar"].includes(language) ? "rtl" : "ltr";
  for (const el of document.querySelectorAll("[data-copy]")) el.textContent = t(el.dataset.copy);
  $("filter").placeholder = t("search");
  $("title").textContent = t(data?.mode || "snapshot");
  $("notice").textContent = t(noticeState);
}
function update() {
  localize();
  $("details").hidden = !data;
  if (!data) { resize(); return; }
  const planOnly = data.mode === "plan";
  $("record-section").hidden = planOnly;
  $("usage-section").hidden = planOnly;
  // Planning does not present missing actual responses as executed counts.
  const counts = planOnly ? {total:data.coverage.total,planned:data.coverage.planned} : data.coverage;
  metricList($("counts"), counts);
  metricList($("budget"), data.budget);
  metricList($("selection"), data.selection_counts);
  roster();
  $("records").replaceChildren();
  if (!data.records.length) $("records").append(node("p", t("no_opinions")));
  for (const item of data.records) {
    const box = node("article", "");
    const heading=node("strong", item.role + " · " + item.stage + " · " + item.status); heading.dir="ltr";
    const opinion=node("p", item.text || t("no_text")); opinion.dir="auto";
    box.append(heading, opinion);
    if (item.usage && Object.keys(item.usage).length) box.append(node("p", t("supplied_counters") + " " + Object.entries(item.usage).map(([k,v]) => t(k) + ": " + v).join("; ")));
    $("records").append(box);
  }
  $("usage").replaceChildren();
  for (const [name, counters] of Object.entries(data.usage)) {
    const box = node("div", "", "metric");
    box.append(node("small", t(name)), node("strong", t("known") + " " + amount(counters.known_subtotal)),
      node("p", t("across") + " " + counters.known_records + " · " + t("all_recorded") + " " + amount(counters.all_recorded_total)));
    $("usage").append(box);
  }
  resize();
}
function render(result) {
  const value = result?.structuredContent;
  if (result?.isError || !value || value.schema !== "roundtable.snapshot.v1" ||
      !["plan_only","host_reported","synthetic"].includes(value.source) ||
      !["plan","report"].includes(value.mode) || (value.source==="plan_only")!==(value.mode==="plan") ||
      !Array.isArray(value.roster) || value.roster.length > 1000 ||
      !Array.isArray(value.records) || value.records.length > 3001 ||
      !value.coverage || !value.usage || !value.budget || !value.selection_counts) {
    data = null; noticeState = "invalid"; update();
    return;
  }
  data = value;
  noticeState = value.source;
  update();
}
$("language").addEventListener("change", () => {
  if (languages.includes($("language").value)) language=$("language").value;
  update();
});
$("filter").addEventListener("input", () => { roster(); resize(); });
for (const el of document.querySelectorAll("details")) el.addEventListener("toggle", resize);
window.addEventListener("message", ev => {
  if (ev.source !== parent || parent === window || (ready && ev.origin !== boundInboundOrigin)) return;
  const msg = ev.data;
  if (!msg || msg.jsonrpc !== "2.0") return;
  if (!ready && msg.id === 1 && msg.result?.protocolVersion === "2026-01-26") {
    boundInboundOrigin = ev.origin;
    parentOrigin = ev.origin && ev.origin !== "null" ? ev.origin : "*";
    ready = true; send({method:"ui/notifications/initialized"});
  } else if (ready && msg.method === "ui/notifications/tool-result") {
    try { render(msg.params); } catch (_) {
      data = null; noticeState = "error"; update();
    }
  } else if (ready && msg.method === "ping" && (typeof msg.id === "number" || typeof msg.id === "string")) {
    send({id:msg.id,result:{}});
  } else if (ready && msg.method === "ui/resource-teardown" && (typeof msg.id === "number" || typeof msg.id === "string")) {
    data = null; noticeState = "waiting"; localize(); $("details").hidden = true; send({id:msg.id,result:{}});
  }
});
send({id:1,method:"ui/initialize",params:{protocolVersion:"2026-01-26",appInfo:{name:"Agent Roundtable snapshot",version:"0.1.0"},appCapabilities:{availableDisplayModes:["inline"]}}});
