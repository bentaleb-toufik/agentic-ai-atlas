"""Generate localized, crawlable entry pages and alternate links."""
from pathlib import Path
from html import escape

BASE = "https://bentaleb-toufik.github.io/agentic-ai-atlas/"
LANG = {"en": "English", "fr": "Français", "ar": "العربية"}
labels = """Developer directory|Répertoire pour développeurs|دليل المطورين
Find your next integration|Trouvez votre prochaine intégration|اكتشف التكامل المناسب لمشروعك
Search agent frameworks, APIs, model offerings and MCP servers.|Explorez les frameworks d’agents, les API, les offres de modèles et les serveurs MCP.|ابحث في أطر الوكلاء وواجهات البرمجة وعروض النماذج وخوادم MCP.
Search by name, provider or ID|Nom, fournisseur ou identifiant|ابحث بالاسم أو المزوّد أو المعرّف
All categories|Toutes les catégories|كل الفئات
All prices|Tous les tarifs|كل الأسعار
Tool calling|Appel d’outils|استدعاء الأدوات
Reset|Réinitialiser|إعادة ضبط
Loading directory…|Chargement du répertoire…|جارٍ تحميل الدليل…
No matches. Try fewer filters.|Aucun résultat. Retirez un filtre.|لا توجد نتائج. جرّب تقليل عوامل التصفية.
Unable to load the directory. Reload to retry.|Échec du chargement. Rechargez la page.|تعذّر تحميل الدليل. أعد تحميل الصفحة.
Show more|Afficher plus|عرض المزيد
All|Tout|الكل
Agents|Agents|الوكلاء
Models|Modèles|النماذج
APIs|API|واجهات البرمجة
MCP servers|Serveurs MCP|خوادم MCP
Zero token rate|Tarif par jeton nul|سعر رموز صفري
Paid|Payant|مدفوع
Unknown|Inconnu|غير معروف
results|résultats|نتيجة
Context|Contexte|السياق
USD per 1M tokens · input / output|USD par million de jetons · entrée / sortie|دولار لكل مليون رمز · إدخال / إخراج
Updated|Mis à jour|آخر تحديث
Partial MCP snapshot|Liste MCP partielle|قائمة MCP جزئية
Prices are indicative. Verify access, costs and permissions with the provider.|Tarifs indicatifs. Vérifiez les accès, coûts et autorisations auprès du fournisseur.|الأسعار تقريبية. تحقّق من الوصول والتكلفة والأذونات لدى المزوّد.
Source|Source|المصدر
Language|Langue|اللغة
Export|Exporter|تصدير
Free tier|Offre gratuite|خطة مجانية"""
categories = """analytics|Analyse|تحليلات
backend|Services backend|خدمات خلفية
cloud|Cloud|سحابة
collaboration|Collaboration|تعاون
customer_relation|Relation client|علاقات العملاء
developer_tools|Outils de développement|أدوات التطوير
ecommerce|Commerce en ligne|تجارة إلكترونية
education|Éducation|تعليم
email|Courriel|بريد إلكتروني
enterprise|Entreprise|مؤسسات
entertainment|Divertissement|ترفيه
financial|Finance|تمويل
forms|Formulaires|نماذج البيانات
hosting|Hébergement|استضافة
inference|Inférence|استدلال
integration|Intégration|تكامل
iot|Objets connectés|إنترنت الأشياء
location|Géolocalisation|مواقع
machine_learning|Apprentissage automatique|تعلّم الآلة
marketing|Marketing|تسويق
media|Médias|وسائط
messaging|Messagerie|مراسلة
monitoring|Supervision|مراقبة
open_data|Données ouvertes|بيانات مفتوحة
orchestration|Orchestration|تنسيق الوكلاء
other|Autres|أخرى
payment|Paiement|دفع
search|Recherche|بحث
security|Sécurité|أمان
social|Réseaux sociaux|شبكات اجتماعية
storage|Stockage|تخزين
support|Assistance|دعم
telecom|Télécommunications|اتصالات
text|Texte|نصوص
time_management|Gestion du temps|إدارة الوقت
tools|Outils|أدوات
transport|Transport|نقل
project_management|Gestion de projet|إدارة المشاريع"""
alternates = "".join(f'<link rel="alternate" hreflang="{k}" href="{BASE}{k}/">' for k in LANG)
for i, lang in enumerate(LANG):
    t = [escape(line.split("|")[i]) for line in labels.splitlines()]
    nav = "".join(f'<a lang="{k}" hreflang="{k}" href="../{k}/" aria-current="{str(k==lang).lower()}">{v}</a>' for k,v in LANG.items())
    tags = {line.split("|")[0]: line.split("|")[i] if i else line.split("|")[0].replace("_"," ").title() for line in categories.splitlines()}
    import json
    folder = Path("docs", lang)
    folder.mkdir(exist_ok=True)
    (folder / "index.html").write_text(f"""<!doctype html>
<html lang="{lang}" dir="{'rtl' if lang=='ar' else 'ltr'}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Agentic AI Atlas · {t[0]}</title><meta name="description" content="{t[2]}">
{alternates}<link rel="alternate" hreflang="x-default" href="{BASE}en/">
<link rel="canonical" href="{BASE}{lang}/"><link rel="stylesheet" href="../style.css">
<script type="application/json" id="translations">{json.dumps([t,tags])}</script>
<script defer src="../app.js"></script></head><body>
<header><div class="wrap bar"><strong><span>◈</span> Agentic AI Atlas</strong><nav aria-label="{t[27]}">{nav}</nav></div></header>
<main class="wrap"><section class="hero"><small>{t[0]}</small><h1>{t[1]}</h1><p>{t[2]}</p>
<div id="stamp"></div></section>
<form><input aria-label="{t[3]}" type="search" dir="auto" id="q" placeholder="{t[3]}">
<div id="kinds"></div><div class="line"><select id="category" aria-label="{t[4]}"><option value="">{t[4]}</option></select>
<select id="price" aria-label="{t[5]}"><option value="">{t[5]}</option><option value="zero">{t[17]}</option><option value="paid">{t[18]}</option><option value="unknown">{t[19]}</option></select>
<label><input id="tools" type="checkbox"> {t[6]}</label><button type="reset">{t[7]}</button></div></form>
<div class="bar"><h2 role="status">{t[8]}</h2><div class="exports">{t[28]} <a href="../atlas.json" download>JSON</a> <a href="../atlas.csv" download>CSV</a> <a href="../atlas.yaml" download>YAML</a></div></div>
<div id="cards"></div><button hidden id="more">{t[11]}</button></main>
<footer class="wrap">{t[25]} <a href="https://github.com/bentaleb-toufik/agentic-ai-atlas">GitHub ↗</a></footer></body></html>""")
Path("docs/index.html").write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Agentic AI Atlas</title><meta http-equiv="refresh" content="0;url=en/"><a href="en/">Agentic AI Atlas</a></html>')
