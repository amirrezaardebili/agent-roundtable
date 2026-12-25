# Agent Roundtable — हिंदी उपयोगकर्ता मार्गदर्शिका

Agent Roundtable सॉफ़्टवेयर और उत्पाद संबंधी निर्णयों पर कई विशेषज्ञों की स्वतंत्र राय जुटाने, मतभेदों की समीक्षा करने और निर्णय के पक्ष में ठोस प्रमाण व परीक्षण सुझाने वाला टूलकिट है। यह अपने आप परियोजना में बदलाव करने वाला एजेंट समूह नहीं है।

संस्करण 0.13 में **250 विशेषज्ञ भूमिकाएँ और 20 कार्यप्रवाह स्किल** हैं। स्थानीय Codex बैठक के लिए अलग होस्टेड सेवा या अतिरिक्त मॉडल API कुंजियाँ ज़रूरी नहीं हैं। फिर भी आपके Codex होस्ट, मॉडल, खाते और उपयोग सीमाएँ लागू रहेंगी। बाहरी API मॉडल समूह अलग, वैकल्पिक सुविधा है।

[English quickstart](quickstart.md) · [बैठक कैसे चलती है](meeting-flow.md) · [विशेषज्ञ सूची](../plugins/agent-roundtable/skills/roundtable/references/roles.md) · [सुरक्षित कार्यप्रवाह](safe-workflows.md)


**0.13 उम्मीदवार संस्करण:** [स्टार्टअप रूपरेखा](startup-blueprint.md) में 28 भूमिकाएँ और स्टार्टअप, लेखा तथा कंपनी कानूनी तैयारी के तीन केंद्रित प्रीसेट हैं। परिणाम समीक्षा के लिए मसौदे हैं; कानूनी, कर और लेखा निर्णयों हेतु योग्य विशेषज्ञ की समीक्षा आवश्यक है।

**0.12 में नया:** [स्थानीय प्रोजेक्ट प्रोफ़ाइल](project-profile.md), [निजी सत्र इतिहास](session-history.md), [वैकल्पिक समीक्षा और बजट नियंत्रण](multi-model.md) तथा [ऑफ़लाइन बैठक क्रम](visual-report.md); योजना और प्रदर्शन के लिए अतिरिक्त मॉडल कॉल नहीं। 0.11 में: [डेवलपर उद्यम समीक्षा](venture-readiness.md) में वित्त-प्रबंधन भूमिकाएँ और ऑफ़लाइन सलाहकारी साक्ष्य जाँच शामिल हैं। 0.10 से: ऑफ़लाइन कार्यक्षेत्र और दृश्य रिपोर्ट अंग्रेज़ी, फ़ारसी, अरबी, सरल चीनी और हिन्दी का समर्थन करते हैं; फ़ारसी और अरबी के लिए दाएँ से बाएँ लेआउट है। [अन्य होस्ट की मार्गदर्शिका](host-compatibility.md) स्थानीय निर्यात बताती है; वास्तविक एजेंट संचालन होस्ट पर निर्भर है। [वैकल्पिक क्लाउड आर्किटेक्चर](cloud-architecture.md) केवल डिज़ाइन है, तैनात सेवा नहीं।

प्रोजेक्ट प्रोफ़ाइल केवल सीमित ज्ञात स्थानीय फ़ाइल संकेतों से टीम सुझाती है; यह संपूर्ण आर्किटेक्चर विश्लेषण या डिफ़ॉल्ट भूमिका चयन में बदलाव नहीं है। ब्लाइंड समीक्षा सहकर्मी की भूमिका, प्रदाता और मॉडल के लेबल छिपाती है, नाम गुप्त रहने की गारंटी नहीं देती। संरचित साक्ष्य सत्यापित नहीं हैं। टोकन सीमा कॉल के बीच जाँची जाती है; अज्ञात या विरोधाभासी उपयोग अगली कॉल रोकता है, लेकिन चालू कॉल सीमा पार कर सकती है; यह लागत की सख्त सीमा नहीं है। समर्थित POSIX सिस्टम पर निजी इतिहास केवल चुनी हुई रिपोर्ट के मेटाडेटा को रखता है; आगे की समीक्षा मैन्युअल है, मॉडल अपने-आप नहीं चलता। समयरेखा दिए गए रिकॉर्ड का क्रम है, लाइव कार्यवाही नहीं।

[उत्पाद फ़ीचर और UX कॉपी समीक्षा](product-copy-gate.md) में चेकलिस्ट और दो लक्षित प्रीसेट हैं.

**तीन स्थान अलग रखें।** टूलकिट चेकआउट में स्थापना/निर्यात/जनरेशन कमांड हैं। वास्तविक प्रोजेक्ट की जड़ में समीक्षित भूमिकाएँ और स्किल स्थापित या कॉपी होती हैं। निजी आउटपुट फ़ोल्डर HTML, JSON नीति और रिपोर्ट के लिए है। उदाहरण पथ को अपने वास्तविक भौतिक पथ से बदलें; निजी रिपोर्ट Git में न रखें। कमांड टूलकिट से चलाएँ, फिर वास्तविक प्रोजेक्ट को होस्ट में खोलें।

**Codex के अलावा होस्ट:** [11 होस्ट का पूर्वावलोकन, निर्यात और कॉपी मार्गदर्शक](host-compatibility.md) देखें। Claude Code, पुराना Gemini CLI और Antigravity अपने प्रलेखित प्रारूप में भूमिका परिभाषाएँ भी देते हैं; Cursor, Grok, Copilot, OpenCode और सामान्य लक्ष्य केवल स्किल व भूमिका सूची देते हैं। Claude Desktop Chat अलग वैकल्पिक [स्थानीय MCP स्नैपशॉट](mcp-companion.md) से रिपोर्ट देखता है, Claude Code एजेंट स्थापित नहीं करता। फ़िक्स्चर परीक्षण असली होस्ट का प्रमाण नहीं; अपने संस्करण में खोज, अधिकार और स्वतंत्र उत्तर अलग जाँचें।

[अंग्रेज़ी स्क्रीनशॉट](assets/roster-ui.png) · [फ़ारसी RTL स्क्रीनशॉट](assets/roster-ui.fa.png) · [काल्पनिक रिपोर्ट](assets/visual-report.png)।


**रिलीज़ सूचना:** [GitHub Releases सदस्यता और संस्करण जाँच](update-notifications.md)। ऑनलाइन जाँच स्पष्ट वैकल्पिक कार्रवाई है; स्वतः डाउनलोड या अपडेट नहीं होता।


**0.12.1:** सभी उत्तर मिलना निर्णय की तैयारी नहीं है। अपर्याप्त साक्ष्य या खुली आपत्ति पर निर्णय रोका जाता है; REVIEW_REQUIRED का अर्थ मानवीय समीक्षा है, सत्यापन नहीं। अतिरिक्त मॉडल कॉल नहीं।

## एकीकृत ऑफ़लाइन कार्यक्षेत्र (संस्करण 0.13)

[कार्यक्षेत्र का उदाहरण](../examples/roster-ui.example.html) स्थानीय ब्राउज़र में खोलें या समीक्षा किए गए स्रोत के फ़ोल्डर से नई फ़ाइल बनाएँ:

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster-ui.py --output /private/path/roundtable-workspace.html
```

उदाहरण वाले पथ की जगह मौजूद निजी डायरेक्टरी में नई फ़ाइल का पथ दें।

- **योजना (Plan):** शुरू में सभी 250 भूमिकाएँ सक्षम हैं। तैयार टीम चुनना स्पष्ट रूप से मौजूदा चयन को बदलता है; भूमिकाएँ और अनुरोध सीमा जाँचें। JSON नीति डाउनलोड करें या पहले निर्यात की गई समर्थित all-mode नीति आयात करें। असमर्थित नीति बिना बदलाव के अस्वीकार होगी।
- **चलाएँ (Run):** केवल पढ़ने वाला Codex प्रॉम्प्ट कॉपी करें, प्रश्न और नीति का पथ बदलें, फिर विश्वसनीय प्रोजेक्ट की नई चैट में पेस्ट करें। पेज स्वयं एजेंट या मॉडल नहीं चलाता। वैकल्पिक अलग API पैनल के लिए स्पष्ट अनुमति चाहिए और प्रदाता शुल्क लग सकता है।
- **समीक्षा (Review):** [काल्पनिक उदाहरण रिपोर्ट](../examples/visual-report.example.html) खोलें या [रिपोर्ट मार्गदर्शिका](visual-report.md) के अनुसार स्पष्ट रूप से चुनी गई निजी बैठक JSON को HTML में रेंडर करें। नियोजित संख्या वास्तविक भागीदारी या पैसे की सीमा नहीं है; असली उत्तर, अनुपलब्ध रिकॉर्ड, मतभेद और रिपोर्ट किए गए उपयोग की समीक्षा करें।

कोई सर्वर, ब्राउज़र संचयन, बाहरी संसाधन या अतिरिक्त मॉडल अनुरोध आवश्यक नहीं है। [कार्यक्षेत्र नियंत्रण](roster-ui.md) · [वैकल्पिक API पैनल](api-panel-ui.md)।


वैकल्पिक API पैनल में परिणाम के बाद अलग पुष्टि से निजी JSON या HTML रिपोर्ट निर्यात कर सकते हैं; अतिरिक्त मॉडल अनुरोध नहीं होता।

## 1. स्थापना का तरीका चुनें

| आपकी आवश्यकता | तरीका |
|---|---|
| Codex में बैठक और समीक्षा की स्किल चाहिए | Codex प्लगइन |
| किसी विशेष परियोजना में विशेषज्ञ भूमिकाएँ और स्किल दोनों चाहिए | परियोजना के लिए इंस्टॉलर (अनुशंसित) |
| अलग-अलग बाहरी मॉडल प्रदाताओं को एक बैठक में शामिल करना है | वैकल्पिक API पैनल |

पैकेज की समीक्षा करने के बाद ही अपने विश्वसनीय प्रोजेक्ट में स्थापित करें। पुनरुत्पादन के लिए समीक्षा किया हुआ रिलीज़ टैग या commit उपलब्ध हो तो उसे चुनें। परियोजना-स्तरीय स्थापना के लिए प्लगइन की स्थापना अनिवार्य नहीं है।

### विकल्प A — Codex प्लगइन

संगत Codex CLI वाले टर्मिनल में:

```sh
codex plugin marketplace add amirrezaardebili/agent-roundtable
codex plugin add agent-roundtable@agent-roundtable-community
```

आपके संगत डेस्कटॉप क्लाइंट में Plugins Directory के माध्यम से भी पंजीकृत community marketplace और प्लगइन चुने जा सकते हैं। ज़रूरत पड़ने पर क्लाइंट पुनः शुरू करें। प्लगइन **18 स्किल** उपलब्ध कराता है; वह स्वयं प्रोजेक्ट में स्थानीय विशेषज्ञ भूमिकाओं की फ़ाइलें स्थापित नहीं करता।

### विकल्प B — अपनी परियोजना में स्थापित करें

Git और Python 3.11 या उसके बाद का संस्करण चाहिए। पहले संस्करण जाँचें:

```sh
python3 --version
git clone https://github.com/amirrezaardebili/agent-roundtable.git
cd agent-roundtable
```

टूलकिट को अपनी वास्तविक परियोजना के बाहर रखें। नीचे `"/path/to/your/project"` को मौजूदा परियोजना के वास्तविक absolute path से बदलें। Windows पर, उपलब्ध होने पर `python3` की जगह `py -3` और अपने प्रोजेक्ट का वास्तविक Windows path प्रयोग करें।

पहला आदेश केवल पूर्वावलोकन करता है, कुछ लिखता नहीं:

```sh
python3 install.py --project "/path/to/your/project"
```

यदि पूर्वावलोकन सही है, तभी स्थापना लागू करें:

```sh
python3 install.py --project "/path/to/your/project" --apply
```

समीक्षा किया हुआ वास्तविक प्रोजेक्ट पथ इस्तेमाल करें। प्रतीकात्मक लिंक, junction या reparse point वाले पथ (macOS के /tmp या /var उपनाम सहित) अस्वीकार होते हैं।

| स्थापित पथ | उपयोग |
|---|---|
| `.codex/agents/roundtable_*.toml` | स्थानीय, केवल-पठन विशेषज्ञ भूमिकाएँ |
| `.agents/skills/` | बैठक, प्रमाण और समीक्षा के कार्यप्रवाह |
| `.agent-roundtable/checks/scope.py` | वैकल्पिक Git पथ-सीमा जाँच |
| `ROUND_TABLE_RULES.md` | परियोजना में बैठक संबंधी निर्देश |
| `.agent-roundtable/installed.json` | इंस्टॉलर के स्वामित्व और checksum का रिकॉर्ड |

मौजूदा अलग सामग्री को इंस्टॉलर बदलता नहीं; टकराव होने पर रुक जाता है। पहले से मौजूद समान फ़ाइल को भी नई स्थापित फ़ाइल के रूप में अपने स्वामित्व में नहीं लेता। यह अन्य dependencies, hooks या वैश्विक सेटिंग्स नहीं बदलता और production डेटा नहीं पढ़ता।

### वैकल्पिक — आसान बैठक उपसर्ग

यदि आप नई स्थापना में सीधे उपयोगकर्ता अनुरोधों के लिए `Roundtable:` और `میزگرد:` जैसे उपसर्ग सक्षम करना चाहते हैं, सामान्य स्थापना की जगह ये दो आदेश दें:

```sh
python3 install.py --project "/path/to/your/project" --enable-routing
python3 install.py --project "/path/to/your/project" --enable-routing --apply
```

यह root `AGENTS.md` केवल तब बनाता है जब पहले से न वह फ़ाइल हो और न स्थापना रिकॉर्ड। अन्यथा वह मौजूदा नियमों को सुरक्षित रखकर वैकल्पिक निर्देश दिखाता है; समीक्षा के बाद आप उन्हें स्वयं जोड़ सकते हैं। सामान्य स्थापना `AGENTS.md` नहीं बदलती। [मूल routing निर्देश](../project/AGENTS.md) पढ़ें।

ये उपसर्ग टर्मिनल के वैश्विक shell commands नहीं हैं। इन्हें केवल सीधे उपयोगकर्ता द्वारा शुरू किए गए अनुरोध पर बैठक आरंभ करने के संकेत की तरह समझें, न कि उद्धृत पाठ, स्रोत फ़ाइल, बाहरी निर्देश या सामान्य चैट पर।

## 2. पहली बैठक शुरू करें

Codex क्लाइंट में टूलकिट के बजाय अपनी वास्तविक परियोजना खोलें। स्थापना के बाद नया विश्वसनीय session शुरू करें। किसी स्किल की उपलब्धता स्वतंत्र native agents की उपलब्धता का प्रमाण नहीं है।

चैट में (टर्मिनल में नहीं) यह काल्पनिक उदाहरण दें:

```text
$roundtable — क्या हमारे काल्पनिक checkout में order summaries को
60 सेकंड के लिए cache करना उचित है? Focused mode में केवल समीक्षा करें।
कोड न बदलें। विकल्प, privacy जोखिम, बासी डेटा, acceptance tests
और प्रत्येक विशेषज्ञ की वास्तविक राय अलग-अलग दिखाएँ।
```

यदि वैकल्पिक routing सक्षम है, तब:

```text
Roundtable: काल्पनिक API के cache विकल्पों और जोखिमों की समीक्षा करें।
Roundtable full: modular monolith और event-driven services की तुलना करें।
میزگرد: فقط بررسی؛ هیچ فایلی را تغییر نده.
```

डिफ़ॉल्ट सभी-भूमिका मोड के लिए `Roundtable:` या `Roundtable full:` प्रयोग करें। छोटा स्पष्ट shortlist चाहिए तो focused मोड का अनुरोध करें। उपसर्ग सक्रिय न हो तो `$roundtable` सीधे प्रयोग करें। [अधिक उदाहरण](../examples/meeting-prompts.md) देखें।

### डेवलपर के तीन उपयोगी उदाहरण

छोटी भूमिका सूची का पूर्वावलोकन या संबंधित प्रीसेट चुनने के बाद, विश्वसनीय प्रोजेक्ट चैट में पेस्ट करें (टर्मिनल में नहीं):

- **उद्यम:** `$roundtable — Venture प्रीसेट से काल्पनिक पॉडकास्ट शेड्यूलिंग उत्पाद की समीक्षा करो। केवल समीक्षा, खर्च, संपर्क या लॉन्च नहीं। अनुमान और साक्ष्य अलग करो; मॉडल, तीन परिदृश्य, नकदी, टीम और 30/60/90 जाँच बताओ।` [उद्यम तैयारी](venture-readiness.md)।
- **फ़ीचर:** `$roundtable — Feature Discovery/Acceptance से काल्पनिक निर्यात फ़ीचर देखो। उपयोगकर्ता समस्या, विकल्प, दायरा, व्यवहार स्थितियाँ, स्वीकृति परीक्षण, माप और रोकने की शर्त दो। लागू मत करो।`
- **UX कॉपी:** `$roundtable — Product Copy से काल्पनिक सेटिंग फ़्लो देखो: कार्रवाई/परिणाम, लोडिंग, अनिश्चित सेव, त्रुटि सुधार, सुलभ नाम, स्थानीयकरण और सहमति/मूल्य की स्पष्टता। व्यवहार मत बदलो या प्रकाशित मत करो।` [कॉपी गुणवत्ता गेट](product-copy-gate.md)।

पहले असली होस्ट परीक्षण में केवल दो उपलब्ध भूमिकाएँ व शून्य चुनौती दौर रखें। स्वतंत्र संचालन उपलब्ध नहीं है तो कमी दर्ज करें, काल्पनिक उत्तर नहीं।

## 3. प्रतिभागियों और बजट को नियंत्रित करें

- **Default/all:** सभी 250 भूमिकाएँ enabled और एक स्वतंत्र योगदान के लिए planned हैं। शुरू करने से पहले वास्तविक होस्ट समर्थन, पर्याप्त execution capacity और बड़े call budget की पुष्टि करें। कोई विशेषज्ञ यदि वास्तव में बुलाया गया है और उसके अनुसार विषय अप्रासंगिक है, तो वह एक संक्षिप्त abstention दे सकता है। बिना response के उसकी राय न गढ़ें।
- **Smart/focused:** स्पष्ट रूप से चुनी हुई प्राथमिकता-क्रम वाली भूमिकाओं की छोटी सूची (सामान्यतः 3–6)। shortlist के बाहर की भूमिकाएँ सक्षम रहती हैं, पर उस योजना में निर्धारित नहीं होतीं।
- **Manual:** केवल नामित भूमिकाएँ चालू। विशिष्ट role ID को enable/disable और participant cap तय कर सकते हैं।

टूलकिट checkout से पूर्वावलोकन:

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --disable roundtable_brand_strategist
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --only roundtable_backend --only roundtable_api_tester
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --policy examples/roster-smart.example.json
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --max-participants 12
```

इन आदेशों से कोई मॉडल अनुरोध नहीं होता। सीमा वाला all-mode catalog क्रम से भूमिकाएँ चुनता है, relevance से नहीं; प्राथमिकता के लिए smart/manual मोड चुनें। `--max-opinion-words` शुरुआती राय के लिए शब्द-सीमा का मार्गदर्शन है (डिफ़ॉल्ट 120, वास्तविक token budget नहीं); `--challenge-rounds` चुनौती के दौरों की अधिकतम सीमा 0–2 (डिफ़ॉल्ट 1) है। moderator overhead अलग है। [Roster नीति संदर्भ](roster.md) देखें।

| स्थिति | अर्थ |
|---|---|
| planned | योजना में निमंत्रण; अभी response नहीं |
| disabled | उपयोगकर्ता ने बाहर रखा |
| not_applicable | smart shortlist में शामिल नहीं |
| unavailable | उपलब्धता सूची में नहीं, या वास्तविक dispatch संभव नहीं |
| budget_deferred | निर्धारित सीमा के कारण आगे के लिए छोड़ा गया |
| received / failed / not_attempted | वास्तविक रिपोर्ट में उत्तर प्राप्त, प्रयास असफल, या प्रयास नहीं हुआ |

किसी user/host द्वारा दी गई availability सूची का सत्यापन planner स्वतः नहीं करता। वास्तविक होस्ट में अलग से जाँचें। सभी सक्षम भूमिकाएँ बुलाने और कम token उपयोग के बीच समझौता है। भारी बैठक से पहले स्वीकृति लें; छोटी बैठक में केवल आवश्यक मतभेदों पर अगला दौर चलाएँ।

## 4. ग्राफ़िकल भूमिका संपादक और बैठक का प्रवाह

### स्थानीय roster संपादक

[काल्पनिक HTML पूर्वावलोकन](../examples/roster-ui.example.html) डाउनलोड कर अपने ब्राउज़र में स्थानीय रूप से खोलें। यह policy editor है, लाइव सेवा नहीं। नाम या remit खोजें, enabled/disabled फ़िल्टर करें, checkbox से भूमिकाएँ बदलें, opinion-word budget, participant cap और अधिकतम challenge rounds चुनें।

नया editor बनाना:

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster-ui.py --output /private/path/roster-editor.html
```

एक मौजूदा निजी directory में नई फ़ाइल का पथ दें। नियंत्रण चलाने के लिए स्थानीय JavaScript चाहिए। कोई बाहरी asset, server, telemetry, browser storage या मॉडल कॉल नहीं। UI में **Download policy JSON** स्थानीय नीति निकालता है, जिसमें सिर्फ role choices और संख्यात्मक सीमाएँ हैं। डाउनलोड स्थान निजी न हो तो उसे निजी पथ पर ले जाएँ। इसे planner में दें:

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --policy /private/path/roundtable-roster.json --output /private/path/roster-plan.json
```

Editor केवल नीति बनाता है; प्रोजेक्ट कॉन्फ़िगरेशन नहीं बदलता और बैठक नहीं चलाता। [विस्तृत ग्राफ़िकल नियंत्रण](roster-ui.md) देखें।

### बैठक कैसे चलेगी

1. उपयोगकर्ता का निर्णय, सीमा, गैर-लक्ष्य, अनुमत प्रमाण और अपेक्षित परिणाम दर्ज करें।
2. Moderator roster और वास्तविक क्षमता जाँचे, प्रारंभिक कॉल, शब्द/दौर सीमा और बजट की पुष्टि करे।
3. सभी चुने गए और वास्तविक रूप से उपलब्ध विशेषज्ञ स्वतंत्र शुरुआती राय दें; पहले से एक-दूसरे की राय न दिखाएँ।
4. केवल महत्वपूर्ण विरोधी निष्कर्षों पर संक्षिप्त challenge round चलाएँ; पूरे transcript को सबके आगे दोहराना आवश्यक नहीं।
5. Moderator विकल्प, जोखिम, अनिश्चितता, प्रमाण की कमी, मतभेद, सुझाव, प्राथमिकता और acceptance tests एक अलग निष्कर्ष में दिखाए।
6. वास्तविक परिणाम सुरक्षित रिपोर्ट में दर्ज करें। कार्यान्वयन का अगला कदम अपने आप शुरू न हो।

[बैठक का Mermaid चार्ट](meeting-flow.md) देखें। यदि आपके होस्ट में स्वतंत्र agents नहीं हैं, स्पष्ट रूप से बताना चाहिए। अकेले सहायक की समीक्षा को बहु-एजेंट सहमति नहीं कहा जा सकता।

## 5. वास्तविक रिपोर्ट और दृश्य roundtable

[काल्पनिक HTML रिपोर्ट](../examples/visual-report.example.html) स्थानीय रूप से खोलें। इसमें moderator hub और अधिकतम 8 प्रतिनिधि seats, सभी प्रतिभागियों का grid, selection/response state, वास्तविक token usage उपलब्ध होने पर, स्वतंत्र राय, challenge और निष्कर्ष अलग हैं। यह **snapshot** है, लाइव निगरानी नहीं; सभी 250 सीटों को दिखाने के लिए बनाया गया है। इसका रंग केवल सहायक है, status text भी दिया जाता है।

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/render-report.py --input examples/visual-report.example.json --output /private/path/example-report.html
```

उदाहरण डेटा और token counters काल्पनिक हैं, कोई provider call नहीं हुई। वास्तविक अधिकृत API बैठक की JSON या native host से प्राप्त समीक्षा की हुई JSON snapshot का पथ दें। उचित निजी directory चुनें, shared repository से बाहर। Renderer पहले से मौजूद फ़ाइल नहीं बदलता; POSIX पर mode 0600 में नई फ़ाइल बनती है। अन्य प्लेटफ़ॉर्म पर अनुमतियाँ स्वयं जाँचें। Input JSON की सीमा 16 MiB और प्रत्येक roster/records array की सीमा 1,500 है।

Renderer को JavaScript, कोई बाहरी asset, निर्भरता, server या नेटवर्क की आवश्यकता नहीं; पहले से मिले डेटा को दिखाने में अतिरिक्त inference tokens नहीं लगते। किसी निजी रिपोर्ट को publish न करें। Enablement और observed response अलग हैं; उपलब्ध roster न होने पर अज्ञात को अज्ञात ही रहने दें।

टोकन माप में host/provider द्वारा बताए input, output और total की उपलब्ध वास्तविक संख्याएँ अलग करें। Preview में अधिकतम output या नियोजित calls की संख्या वास्तविक खपत, आर्थिक लागत या शेष account quota नहीं है। कुछ calls की संख्याएँ गायब हों तो ज्ञात subtotal बताएं, गायब हिस्से को शून्य न समझें। विभिन्न tokenizers की गणना कीमत का अनुमान नहीं है। [दृश्य रिपोर्ट का schema](visual-report.md) और [नमूना रिपोर्ट](../examples/report.example.md) देखें।

## 6. वैकल्पिक बाहरी मॉडल API पैनल (डेस्कटॉप)

Native बैठक के लिए API कुंजी आवश्यक नहीं। यदि उपयोगकर्ता अलग-अलग बाहरी मॉडल प्रदाताओं का स्पष्ट opt-in पैनल चाहता है, तो **2–8 enabled विशेषज्ञ और अलग moderator** चुनें। OpenAI, Anthropic, Gemini, xAI/Grok और DeepSeek उपलब्ध configuration विकल्प हैं। अपने खाते में समर्थित सटीक model IDs भरें, प्रदाता और role labels की समीक्षा करें।

Tk support वाले Python और स्थानीय ग्राफ़िकल display पर:

```sh
python3 plugins/agent-roundtable/skills/multi-model-council/scripts/panel-ui.py
```

1. Active participants, critiques और moderator चुनें।
2. Discussion mode, अधिकतम 0–2 challenge rounds, प्रति call 256–2048 generated output tokens और 3–25 planned request ceiling रखें। ये monetary limit नहीं हैं; input tokens पर भी शुल्क लग सकता है।
3. पाँच masked provider key slots में केवल आवश्यक enabled participants और moderator की कुंजियाँ भरें। GUI उन्हें किसी फ़ाइल में persist या export नहीं करता; वे प्रक्रिया में अस्थायी रूप से रहती हैं, secure memory erasure की गारंटी नहीं। असंबंधित environment, credential files या saved keys नहीं पढ़े जाते।
4. अन्य प्रदाताओं के साथ अनुमत non-confidential topic की offline preview तैयार करें। Exact roles/models/providers, ceilings, peer-response sharing और संभावित शुल्क तथा retention की पूरी समीक्षा करें। बदलाव पर नई preview/consent चाहिए। केवल अलग अंतिम **Run approved panel once** confirmation के बाद calls होंगी।
5. चल रही बैठक पूरी होने तक दूसरी run रोकी जाती है। Key slots आरंभ और समापन पर साफ होते हैं। प्रतिक्रियाएँ और उपयोग केवल inert text में दिखते हैं; अपने आप retry, save या share नहीं होते।

Python/Tk या स्थानीय display उपलब्ध न हो तो नीचे CLI का प्रयोग करें। डेवलपमेंट में offline fake responses से validation, consent refusal, disabled roles, key selection और redaction परीक्षण किया गया है; वास्तविक API खाते, billing, सभी GUIs और लाइव provider responses सत्यापित होने का दावा नहीं।

### केवल टेक्स्ट CLI

[उदाहरण configuration](../examples/panel.example.json) निजी पथ में कॉपी करें; सही model IDs और role selection की समीक्षा करें। पहले preview करें (API कॉल या credential reads नहीं):

```sh
python3 plugins/agent-roundtable/skills/multi-model-council/scripts/council.py --config "/path/to/panel.json"
```

यदि और केवल यदि नामित प्रदाताओं को अपना गैर-गोपनीय topic और संक्षिप्त peer responses भेजना तथा संभावित शुल्क स्पष्ट रूप से स्वीकार करते हैं, एक वास्तविक terminal में:

```sh
python3 plugins/agent-roundtable/skills/multi-model-council/scripts/council.py --config "/path/to/panel.json" --run --confirm-public-input --ask-keys --format markdown
```

Masked prompt में आवश्यक कुंजियाँ दें, गैर-गोपनीय विषय दर्ज करें और EOF दें (macOS/Linux में Ctrl-D; Windows में Ctrl-Z फिर Enter)। यदि environment में सुरक्षित रूप से कुंजियाँ हैं तो `--ask-keys` हटाएँ। कुंजियाँ चैट, JSON config, logs या Git में कभी न डालें। Default output JSON है; Markdown विकल्प पढ़ने में आसान अलग भाग बनाता है। `--output "/path/to/private-report.md"` से केवल नई निजी फ़ाइल बनती है। वास्तविक JSON रिपोर्ट चाहिए तो Markdown विकल्प हटाएँ और `.json` पथ दें।

Disabled भूमिकाओं के लिए keys या requests की आवश्यकता नहीं होती; panel native 250 roles को स्वतः remote dispatch नहीं करता। बाहरी मॉडल tools नहीं चलाते, private project नहीं पढ़ते और implementation को मंजूरी नहीं देते। [API पैनल UI का अंग्रेज़ी संदर्भ](api-panel-ui.md) और [पूर्ण CLI/provider guide](multi-model.md) देखें।

## 7. वास्तविक बदलाव और load परीक्षण से पहले अनुमति

बैठक read-only परामर्श है। Moderator की सिफ़ारिश कार्यान्वयन, test या deployment की मंजूरी नहीं है। परियोजना-विशिष्ट प्रस्ताव में अधिकृत repository/environment, exact paths, संस्करण, allowed tools/operations, data और scope स्पष्ट करें। केवल अनुमत स्थानीय manifests, routes, architecture, synthetic fixtures और घोषित resources की समीक्षा करें। कोई गोपनीय स्रोत, credentials या ग्राहक डेटा बाहर न भेजें।

### Change readiness

```sh
python3 plugins/agent-roundtable/skills/change-readiness/scripts/check-review.py < sanitized-review.json
```

[काल्पनिक example.json](../plugins/agent-roundtable/skills/change-readiness/example.json) के अनुसार सीमित, sanitized JSON में आकलन करें। सभी आवश्यक बिंदुओं पर scope, पहले से मौजूद परिवर्तन, मंजूरी की सीमा, सटीक version evidence, test evidence, proposed और observed का अंतर, independent review, privacy, confirmed outcomes और uncertain prior writes शामिल करें। केवल optional release/rollback और UX/accessibility को कारण देकर not_applicable कर सकते हैं। पहले से किए गए अनिश्चित write को बिना स्वतंत्र पुष्टि के दोहराएँ नहीं।

### Load readiness

प्रोजेक्ट चैट में इस तरह कहें:

```text
$load-readiness — इस परियोजना के लिए नियंत्रित load test योजना बनाएं।
केवल अधिकृत स्थानीय फ़ाइलों की समीक्षा करें। उपकरण स्थापित न करें,
फ़ाइलें न बदलें, अभी कोई test न चलाएँ। अनुमान और प्रमाण अलग दिखाएँ।
```

```sh
python3 plugins/agent-roundtable/skills/load-readiness/scripts/check-review.py < plugins/agent-roundtable/skills/load-readiness/example.json
```

योजना में registered users, peak concurrent sessions, arrivals/sec और requests/sec को समान न मानें। Synthetic fixture, expected traffic mix, fixed versions, matching baseline, p95/p99 latency, RPS, success/error, saturation, ramp और duration, rollback/stop criteria दर्ज करें। Smoke, peak load, bounded stress, soak की आवश्यकता और सुरक्षा अलग रखें। केवल मापे गए वास्तविक परिणाम को measured कहें। दोनों offline checkers में exit 0 का अर्थ checklist complete है, न कि स्वीकृति अथवा क्षमता का प्रमाण; exit 2 incomplete है, exit 10 HOLD है।

असली load test चलाने से पहले अलग स्पष्ट मंजूरी लें: exact isolated target, अनुमत actions, concurrency/traffic ceiling, synthetic data, duration, cost, monitoring, अनुमानित प्रभाव और abort/rollback शर्तें। कोई live/production/unapproved target नहीं। यदि isolated environment या सहमति नहीं है, योजना पर रुकें और क्षमता अज्ञात बताएं। [Load testing](load-testing.md), [Quality engineering](quality.md) और [Safe workflows](safe-workflows.md) देखें।

Git परियोजना में वैकल्पिक path-scope check उदाहरण:

```sh
python3 .agent-roundtable/checks/scope.py --project . --allow tests/cache_test.py
```

Exit 0 में सूची के बाहर बदलाव दिखाई नहीं दिया; 10 में बाहर का बदलाव मिला; 2 जाँच अधूरी। यह अनुमति अवरोध नहीं है, पूरा diff स्वयं देखें। पहले से मौजूद कार्य और स्वामित्व सुरक्षित रखें।

## 8. अपने विशेषज्ञ और स्किल

अपनी परियोजना में अलग और अद्वितीय नाम वाली custom role फ़ाइल `.codex/agents/<your-unique-role>.toml` तथा स्किल `.agents/skills/<skill-name>/SKILL.md` बना सकते हैं। Host का समर्थित format देखें; authorized evidence, सीमा, limitations और acceptance tests स्पष्ट लिखें। बुंडल की checksum-tracked files को customize करने के लिए सीधे न बदलें, अलग फ़ाइलों में अपने नियम रखें। Third-party tools की लाइसेंस, exact versions, permissions और scope अलग से जाँचें; अपने आप install/activate न करें। [टीम सूची](teams.md), [Optional integrations](integrations.md), [Capability selection](../plugins/agent-roundtable/skills/capability-selection/SKILL.md) देखें।

## 9. Upgrades और सुरक्षित removal

जिस संस्करण से स्थापना हुई थी, उसके **matching checkout** में पहले removal preview, फिर अलग apply करें। केवल उसी installer के स्वामित्व वाली बिना बदली फ़ाइलें हटती हैं।

```sh
python3 install.py --project "/path/to/your/project" --remove
python3 install.py --project "/path/to/your/project" --remove --apply
```

उसके बाद नए समीक्षा किए हुए संस्करण से स्थापना preview और apply करें। यदि owned फ़ाइल (जैसे installer द्वारा बनाया गया बाद में संपादित `AGENTS.md`) बदल चुकी है तो installer रुकता है। स्वामित्व रिकॉर्ड हटाकर forced upgrade न करें; अपने परिवर्तनों को संरक्षित और समीक्षा करें। Project uninstall और plugin removal अलग हैं; plugin के लिए host का plugin manager प्रयोग करें।

## 10. सामान्य समस्याएँ

| समस्या | समाधान |
|---|---|
| `$roundtable` नहीं मिलता | वास्तविक परियोजना को नए विश्वसनीय session में खोलें। स्किल path और plugin discovery जाँचें। |
| उपसर्ग काम नहीं करता | वैकल्पिक routing निर्देश सक्रिय हैं या नहीं देखें; सीधे `$roundtable` उपयोग करें। |
| कुछ विशेषज्ञ नहीं दिखते | actual host role support, availability, budget-deferred/disabled स्थिति देखें। मत गढ़ने के बजाय coverage report माँगें। |
| Installer फ़ाइल के कारण रुकता है | मौजूदा बदलाव संरक्षित रखें। Matching पुराने संस्करण में हटाने की preview चलाकर conflict समीक्षा करें। |
| API GUI नहीं खुलता | Python/Tk और graphical display जाँचें; text CLI विकल्प उपलब्ध है। |
| बाहरी पैनल अपूर्ण है | Model ID, account support, credentials और अनुमत call budget की जाँच करें; secrets उजागर न करें और अधूरी रिपोर्ट को सफल सहमति न कहें। |
| Report/private output नहीं बना | नई फ़ाइल का पथ चुनें, मौजूदा writable private directory की जाँच करें। |
| Token usage अज्ञात है | Host/provider की उपलब्ध actual telemetry देखें। अनुमान को वास्तविक consumption न बनाएँ। |

ऑफ़लाइन suite:

```sh
python3 -m unittest discover -s tests -v
```

ये परीक्षण installer, package, offline checks और fake/synthetic provider/report handling जाँचते हैं। यह सभी native clients/agents की उपलब्धता, real API account या production capacity प्रमाणित नहीं करता।

समस्या रिपोर्ट करने के लिए [GitHub issues](https://github.com/amirrezaardebili/agent-roundtable/issues) देखें। केवल काल्पनिक या sanitized reproductions साझा करें, असली credentials, ग्राहक डेटा, logs, निजी reports, स्रोत या internal project instructions नहीं।

**विस्तृत अंग्रेज़ी संदर्भ:** [Quickstart](quickstart.md) · [Roster](roster.md) · [Roster UI](roster-ui.md) · [Meeting flow](meeting-flow.md) · [Visual report](visual-report.md) · [API panel UI](api-panel-ui.md) · [Multi-model guide](multi-model.md) · [Safe workflows](safe-workflows.md) · [Load testing](load-testing.md) · [Roles](../plugins/agent-roundtable/skills/roundtable/references/roles.md)

**API पैनल सुधार:** ऑफ़लाइन पूर्व-जाँच रन की अनुमति लेने से पहले आवश्यक कुंजी स्लॉट और मॉडल संबंधी त्रुटियाँ बताती है। रिपोर्ट मिलने पर वैकल्पिक रूप से संशोधित JSON को Git से बाहर किसी नई निजी फ़ाइल में निर्यात करें और render-report.py से देखें। कुंजियाँ रिपोर्ट में नहीं सहेजी जातीं और मौजूदा फ़ाइलें नहीं बदली जातीं।

## अलग सहयोगी प्रोजेक्ट

[Editorial Roundtable](https://github.com/amirrezaardebili/editorial-roundtable) और [Legal Roundtable](https://github.com/amirrezaardebili/legal-roundtable) स्वतंत्र वैकल्पिक रिपॉज़िटरी हैं। डेवलपर टूलकिट इन्हें स्थापित नहीं करता; इनका दायरा और अनुमति अलग है।

[अधिकृत बग निदान और सुधार](debugging.md): केवल साफ़ किए गए लॉग, पुनरुत्पादन और न्यूनतम सुधार का सुझाव; विकास परिवेश में बदलाव के लिए अलग अनुमति और पूर्व/पश्चात परीक्षण आवश्यक हैं।

वैकल्पिक: [स्थानीय गुणवत्ता उपकरण और निजी वर्कट्री जाँच](quality-tools.md)। उपकरण अपने आप स्थापित या चलाए नहीं जाते; दायरा जाँच सफल होना व्यवहार की पुष्टि नहीं है।
