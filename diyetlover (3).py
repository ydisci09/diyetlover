import os, hashlib, json, threading, webbrowser, urllib.request, urllib.parse
from collections import Counter
from datetime import date, datetime, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler

JSON_DB = "diyetlover_data.json"
ADMIN_PASS = "yusuf123"
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = "gemini-2.5-flash"

DB_LOCK = threading.Lock()

DEFAULT_FOODS = [
    ("Tavuk Göğsü (Pişmiş)",165,31,0,3.6,0),("Tavuk But (Derisiz)",209,26,0,10.9,0),
    ("Dana Biftek (Izgara)",250,26,0,15,0),("Dana Kıyma (Orta Yağlı)",254,17.2,0,20,0),
    ("Izgara Köfte",245,18.5,6.5,16,0.5),("Somon (Izgara)",208,20,0,13,0),
    ("Ton Balığı (Suda)",116,25.5,0,0.8,0),("Haşlanmış Yumurta",155,13,1.1,11,1.1),
    ("Omlet (Sade)",154,10.6,0.6,11.7,0.6),("Menemen",115,6.2,4.5,8.1,2.8),
    ("Pirinç Pilavı",130,2.7,28,0.3,0.1),("Bulgur Pilavı",115,3.1,22,1.5,0.4),
    ("Makarna (Haşlanmış)",131,5,25,1.1,0.6),("Şehriyeli Pirinç Pilavı",138,2.9,28.5,1.2,0.2),
    ("Patates Püresi",113,2,16,4.2,1.5),("Haşlanmış Patates",87,1.9,20.1,0.1,0.9),
    ("Yulaf Ezmesi",389,16.9,66.3,6.9,0),("Pirinç Patlağı (Sade)",387,8.2,81.5,2.8,0.8),
    ("Eti Form Pirinç Patlağı",382,7.9,79.8,2.9,1.1),("Eti Form Kepekli Bisküvi",412,9.2,68.5,9.8,11.4),
    ("Eti Lifalif Yulaf Ezmesi",370,12.6,60.7,7.0,1.2),("Eti Burçak Bisküvi",443,6.8,66.4,15.8,20.5),
    ("Eti Cin Bisküvi",415,4.9,72.0,11.5,34.0),("Eti Karam Bitter Çikolata",545,6.5,48.0,35.0,38.0),
    ("Ülker Çizi Kraker",485,8.4,61.0,22.5,5.2),("Ülker Saklıköy Bisküvi",462,7.1,65.2,18.4,21.0),
    ("Ülker Pötibör Bisküvi",436,7.2,74.5,11.8,22.5),("Ülker Albeni",495,5.1,63.2,24.5,41.0),
    ("Torku Tam Buğdaylı Bisküvi",438,8.1,66.0,15.2,18.5),("Torku Banada Kakaolu Fındık Kreması",542,6.2,56.8,31.5,51.0),
    ("Pınar Süt (Tam Yağlı)",61,3.2,4.8,3.3,4.8),("Pınar Süt (Yarım Yağlı)",46,3.3,4.8,1.5,4.8),
    ("Pınar Protein Süt (Kakaolu)",64,6.0,6.5,1.5,6.2),("Pınar Labne Peynir",205,5.8,3.9,18.5,3.5),
    ("İçim Süt (Tam Yağlı)",62,3.1,4.7,3.4,4.7),("İçim Süzme Peynir",235,13.5,3.2,18.5,3.0),
    ("Sütaş Ayran",37,1.8,2.7,2.0,2.7),("Sütaş Süzme Yoğurt",98,9.0,3.6,5.0,3.6),
    ("Sek Quark (Sade)",76,8.5,4.2,2.8,4.0),("Nestle Nesfit Tam Tahıl Gevreği",374,8.6,76.5,2.5,16.8),
    ("Kellogg's Special K",378,9.0,79.0,1.5,15.0),("Züber Meyve Bar (Kakaolu)",342,6.5,62.0,6.8,44.0),
    ("Tam Buğday Ekmeği",247,13,41,3.4,6),("Beyaz Ekmek",265,9,49,3.2,5),
    ("Lavaş Ekmeği",275,8.2,52,3.1,2.4),("Simit",295,9.5,56,3.5,4.2),
    ("Mercimek Çorbası",75,4.2,11.5,1.4,0.8),("Ezogelin Çorbası",82,3.8,13.2,1.6,1.1),
    ("Yayla Çorbası",68,2.5,8.5,2.6,1.8),("Tarhana Çorbası",78,3.1,12.4,1.8,1.5),
    ("Kuru Fasulye (Pişmiş)",140,8.5,21,2.2,1.2),("Nohut Yemeği",164,8.9,27,2.6,4.8),
    ("Taze Fasulye Yemeği",55,1.8,6.5,2.4,3.1),("Ispanak Yemeği",62,3.1,4.8,3.4,0.6),
    ("Süzme Yoğurt",98,9,3.6,5,3.6),("Ev Yoğurdu",61,3.5,4.7,3.3,4.7),
    ("Beyaz Peynir (Tam Yağlı)",289,17.5,2.5,23.2,2.5),("Kaşar Peyniri",353,25.5,1.4,27.3,0.5),
    ("Lor Peyniri",98,13.5,3.6,3.1,3.0),("Muz",89,1.1,22.8,0.3,12.2),
    ("Elma",52,0.3,13.8,0.2,10.4),("Portakal",47,0.9,11.8,0.1,9.4),
    ("Çiğ Badem",579,21.2,21.6,49.9,4.4),("Ceviz İçi",654,15.2,13.7,65.2,2.6),
    ("Fıstık Ezmesi (Şekersiz)",588,25,20,50,9),("Zeytinyağı",884,0,0,100,0),
    ("Tereyağı",717,0.9,0.1,81,0.1),("Bal",304,0.3,82.4,0,82.1),
    ("Bitter Çikolata (%70)",598,7.8,45.9,42.6,24.0)
]

def norm_tr(s):
    if not s:
        return ""
    tr_map = str.maketrans("İIŞĞÜÖÇıişğüöç", "iisguociisguoc")
    return " ".join(s.translate(tr_map).lower().split())

def load_json_db():
    if not os.path.exists(JSON_DB):
        data = {
            "users": [],
            "foods": [
                {"id": i + 1, "name": f[0], "cal": f[1], "p": f[2], "c": f[3], "f": f[4], "s": f[5], "barcode": ""}
                for i, f in enumerate(DEFAULT_FOODS)
            ],
            "days": {},
            "weights": {},
            "streak_state": {},
            "coach_notes": {}
        }
        save_json_db(data)
        return data
    with open(JSON_DB, "r", encoding="utf-8") as fp:
        data = json.load(fp)
    data.setdefault("users", [])
    data.setdefault("foods", [])
    data.setdefault("days", {})
    data.setdefault("weights", {})
    data.setdefault("streak_state", {})
    data.setdefault("coach_notes", {})
    return data

def save_json_db(data):
    tmp_file = JSON_DB + ".tmp"
    with open(tmp_file, "w", encoding="utf-8") as fp:
        json.dump(data, fp, ensure_ascii=False, indent=2)
    os.replace(tmp_file, JSON_DB)

def get_user_day(data, uid_str, dt):
    user_days = data["days"].setdefault(uid_str, {})
    day_obj = user_days.setdefault(dt, {"date": dt, "meals": [], "water_ml": 0})
    day_obj.setdefault("date", dt)
    day_obj.setdefault("meals", [])
    day_obj.setdefault("water_ml", 0)
    return day_obj

def init_db():
    with DB_LOCK:
        load_json_db()

ONLINE_CACHE = {}

def fetch_off_url(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) DiyetLover/9.0",
            "Accept": "application/json"
        }
    )
    with urllib.request.urlopen(req, timeout=7) as resp:
        return json.loads(resp.read().decode("utf-8", errors="ignore"))

def search_online_foods(query):
    raw_q = (query or "").strip()
    if not raw_q:
        return []
    key = norm_tr(raw_q)
    if key in ONLINE_CACHE and ONLINE_CACHE[key]:
        return ONLINE_CACHE[key]

    results = []
    seen_names = set()

    with DB_LOCK:
        data = load_json_db()
        for f in data["foods"]:
            if key in norm_tr(f["name"]):
                nk = norm_tr(f["name"])
                if nk not in seen_names:
                    seen_names.add(nk)
                    results.append({
                        "name": f["name"], "cal": f["cal"], "p": f["p"],
                        "c": f["c"], "f": f["f"], "s": f["s"], "src": "Kayıtlı"
                    })

    queries_to_try = [raw_q]
    if key != raw_q.lower():
        queries_to_try.append(key)

    for q_str in queries_to_try:
        if len(results) >= 15:
            break
        try:
            q_enc = urllib.parse.quote(q_str)
            url = f"https://world.openfoodfacts.org/cgi/search.pl?search_terms={q_enc}&search_simple=1&action=process&json=1&page_size=20"
            off_data = fetch_off_url(url)
            for p in off_data.get("products", []):
                name = (p.get("product_name_tr") or p.get("product_name") or "").strip()
                brand = (p.get("brands") or "").split(",")[0].strip()
                n = p.get("nutriments", {})
                cal = n.get("energy-kcal_100g") or n.get("energy-kcal")
                if cal is None and n.get("energy_100g"):
                    try:
                        cal = float(n.get("energy_100g")) / 4.184
                    except Exception:
                        cal = None
                if not name or cal is None:
                    continue
                full_name = f"{brand} - {name}" if brand and norm_tr(brand) not in norm_tr(name) else name
                full_name = full_name[:60]
                nk = norm_tr(full_name)
                if nk in seen_names:
                    continue
                seen_names.add(nk)
                results.append({
                    "name": full_name,
                    "cal": round(float(cal), 1),
                    "p": round(float(n.get("proteins_100g") or 0), 1),
                    "c": round(float(n.get("carbohydrates_100g") or 0), 1),
                    "f": round(float(n.get("fat_100g") or 0), 1),
                    "s": round(float(n.get("sugars_100g") or 0), 1),
                    "src": "İnternet"
                })
        except Exception:
            continue

    if results:
        ONLINE_CACHE[key] = results
    return results

def lookup_barcode_food(code):
    clean = "".join(ch for ch in (code or "") if ch.isdigit())
    if not clean:
        return None

    with DB_LOCK:
        data = load_json_db()
        for f in data["foods"]:
            if str(f.get("barcode", "")).strip() == clean:
                return f

    try:
        url = f"https://world.openfoodfacts.org/api/v2/product/{clean}.json"
        off = fetch_off_url(url)
        if off.get("status") != 1:
            return None
        p = off.get("product", {})
        name = (p.get("product_name_tr") or p.get("product_name") or "").strip()
        brand = (p.get("brands") or "").split(",")[0].strip()
        n = p.get("nutriments", {})
        cal = n.get("energy-kcal_100g") or n.get("energy-kcal")
        if cal is None and n.get("energy_100g"):
            try:
                cal = float(n.get("energy_100g")) / 4.184
            except Exception:
                cal = None
        if not name or cal is None:
            return None

        full_name = f"{brand} - {name}" if brand and norm_tr(brand) not in norm_tr(name) else name
        full_name = full_name[:60]
        food_obj = {
            "name": full_name,
            "cal": round(float(cal), 1),
            "p": round(float(n.get("proteins_100g") or 0), 1),
            "c": round(float(n.get("carbohydrates_100g") or 0), 1),
            "f": round(float(n.get("fat_100g") or 0), 1),
            "s": round(float(n.get("sugars_100g") or 0), 1),
            "barcode": clean,
        }

        with DB_LOCK:
            data = load_json_db()
            nk = norm_tr(full_name)
            existing = next((x for x in data["foods"] if norm_tr(x["name"]) == nk), None)
            if existing:
                existing["barcode"] = clean
                food_obj = existing
            else:
                new_fid = max([x["id"] for x in data["foods"]], default=0) + 1
                food_obj["id"] = new_fid
                data["foods"].append(food_obj)
            save_json_db(data)
        return food_obj
    except Exception:
        return None

hp = lambda p: hashlib.sha256(p.encode()).hexdigest()

def calc(w, h, a, g, act, goal):
    bmr = (10*w)+(6.25*h)-(5*a)+(5 if g=="male" else -161)
    cal = bmr*act + (-500 if goal=="lose" else (400 if goal=="gain" else 0))
    return round(bmr,1), round(max(1200,cal),1)

def is_flame_earned(cal_taken, cal_target):
    if not cal_target or cal_target <= 0:
        return False
    return (cal_taken >= cal_target * 0.80) and (cal_taken <= cal_target + 250)

def check_and_touch_24h_streak(data, uid_str, touch=True):
    now = datetime.now()
    st = data["streak_state"].get(uid_str)
    if not st:
        if touch:
            data["streak_state"][uid_str] = {
                "last_seen_ts": now.isoformat(),
                "streak_count": 1,
                "broken": False
            }
        return {"active": True, "expired": False, "remaining_sec": 86400, "streak_count": 1, "last_seen": now.isoformat()}

    last_dt = datetime.fromisoformat(st["last_seen_ts"])
    elapsed = (now - last_dt).total_seconds()
    streak_cnt = st.get("streak_count", 1)

    if elapsed > 86400:
        if touch:
            data["streak_state"][uid_str] = {
                "last_seen_ts": now.isoformat(),
                "streak_count": 1,
                "broken": True
            }
            return {"active": True, "expired": True, "remaining_sec": 86400, "streak_count": 1, "last_seen": now.isoformat()}
        return {"active": False, "expired": True, "remaining_sec": 0, "streak_count": 0, "last_seen": st["last_seen_ts"]}
    else:
        if touch:
            new_cnt = streak_cnt + (1 if now.date() > last_dt.date() else 0)
            data["streak_state"][uid_str] = {
                "last_seen_ts": now.isoformat(),
                "streak_count": new_cnt,
                "broken": False
            }
            return {"active": True, "expired": False, "remaining_sec": 86400, "streak_count": new_cnt, "last_seen": now.isoformat()}
        rem = max(0, int(86400 - elapsed))
        return {"active": True, "expired": False, "remaining_sec": rem, "streak_count": streak_cnt, "last_seen": st["last_seen_ts"]}

def call_gemini_ai(prompt_text, context_text):
    if GEMINI_API_KEY:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
            full_prompt = (
                "Sen DiyetLover uygulamasının samimi, pratik, Türkçe konuşan yapay zeka beslenme ve form asistanısın. "
                "Yanıtların kısa, net, maddeli ve uygulanabilir olsun. Tıbbi teşhis koyma.\n\n"
                f"KULLANICI VERİLERİ:\n{context_text}\n\n"
                f"KULLANICI SORUSU:\n{prompt_text}"
            )
            payload = json.dumps({
                "contents": [{"parts": [{"text": full_prompt}]}],
                "generationConfig": {"temperature": 0.7, "maxOutputTokens": 600}
            }).encode("utf-8")
            req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            return {"reply": text, "mode": "gemini"}
        except Exception as exc:
            return {"reply": f"⚠️ Gemini API bağlantısında hata oluştu: {exc}\n\n" + context_text, "mode": "error"}

    return {"reply": build_local_ai_reply(prompt_text, context_text), "mode": "local"}

def build_local_ai_reply(prompt_text, context_text):
    q = norm_tr(prompt_text)
    header = "🤖 Yerleşik Koç Modu (Canlı Gemini API için GEMINI_API_KEY ortam değişkenini ayarlayabilirsin.)\n\n"
    if any(k in q for k in ["su", "hidrasyon", "bardak"]):
        return header + f"Güncel verilerine göre:\n{context_text}\n\n💡 Su tüketimini gün içine yay: her ana öğünden önce 1 su bardağı (200 ml) içmek hedefe ulaşmanı kolaylaştırır."
    if any(k in q for k in ["protein", "kas", "makro"]):
        return header + f"Makro özetin:\n{context_text}\n\n💪 Protein açığın varsa haşlanmış yumurta, tavuk göğsü (100g = 31g P), ton balığı veya süzme yoğurt/lor peyniri ekleyebilirsin."
    if any(k in q for k in ["aksam", "yemek", "ne yiyeyim", "oneri", "kalori"]):
        return header + f"Bugünkü tablon:\n{context_text}\n\n🍽️ Pratik öneriler:\n• Düşük kalori kaldıysa: 150g ızgara tavuk göğsü + bol salata\n• Orta kalori kaldıysa: 1 kase mercimek çorbası + 150g köfte + 4 yemek kaşığı bulgur pilavı\n• Yüksek kalori kaldıysa: 100g makarna + 180g tavuk göğsü + 1 bardak ayran"
    return header + f"İşte güncel durumun:\n{context_text}\n\nİstersen bana \"akşam ne yiyeyim?\", \"proteinim yeterli mi?\" veya \"su hedefim nasıl?\" gibi sorular sorabilirsin."

HTML = """<!DOCTYPE html><html lang="tr"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"><title>DiyetLover</title><link rel="icon" id="fav" href="data:,"><script src="https://unpkg.com/html5-qrcode@2.3.8/html5-qrcode.min.js"></script><style>
:root{
  --bg-page:#090b0e;
  --ov-bg:rgba(9,11,14,0.56);
  --card-bg:rgba(15,19,26,0.88);
  --card-border:rgba(148,163,184,0.28);
  --panel-bg:rgba(17,22,31,0.92);
  --panel-border:#2d3748;
  --sub-bg:rgba(11,15,22,0.88);
  --prev-bg:rgba(6,78,59,0.28);
  --prev-card:#151d2e;
  --inp-bg:#1e2430;
  --inp-border:#475569;
  --text-main:#f8fafc;
  --text-sub:#cbd5e1;
  --text-muted:#94a3b8;
  --shadow:0 24px 50px rgba(0,0,0,0.72);
  --sec-bg:#334155;
  --sec-text:#ffffff;
}
body.light{
  --bg-page:#e2e8f0;
  --ov-bg:rgba(241,245,249,0.58);
  --card-bg:rgba(255,255,255,0.90);
  --card-border:#cbd5e1;
  --panel-bg:rgba(248,250,252,0.95);
  --panel-border:#cbd5e1;
  --sub-bg:#ffffff;
  --prev-bg:#ecfdf5;
  --prev-card:#ffffff;
  --inp-bg:#ffffff;
  --inp-border:#94a3b8;
  --text-main:#0f172a;
  --text-sub:#334155;
  --text-muted:#64748b;
  --shadow:0 20px 44px rgba(15,23,42,0.16);
  --sec-bg:#e2e8f0;
  --sec-text:#0f172a;
}
*{box-sizing:border-box;font-family:'Segoe UI',system-ui,sans-serif;transition:background-color 0.25s,color 0.25s,border-color 0.25s,transform 0.2s}
body{margin:0;color:var(--text-main);display:flex;justify-content:center;align-items:flex-start;min-height:100vh;background:var(--bg-page);padding:20px 14px;font-size:16px}
.bg{position:fixed;inset:0;z-index:-2;background-size:cover;background-position:center;transition:background-image 1.2s ease-in-out;background-image:url('https://images.unsplash.com/photo-1512621776951-a57141f2eefd?auto=format&fit=crop&w=1600&q=80')}
.ov{position:fixed;inset:0;z-index:-1;background:var(--ov-bg);backdrop-filter:blur(2px)}

#splash{position:fixed;inset:0;z-index:300;background:#f9faf7;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;opacity:1;visibility:visible;transition:opacity 0.5s ease,visibility 0.5s ease}
#splash.out{opacity:0;visibility:hidden;pointer-events:none}
#splash img{width:min(70vw,400px);height:auto;display:block;mix-blend-mode:multiply;animation:splashLogoIn 0.8s cubic-bezier(0.2,0.8,0.2,1) both}
.splash-bar{width:150px;height:4px;border-radius:4px;background:rgba(16,185,129,0.18);overflow:hidden}
.splash-bar i{display:block;height:100%;width:0;border-radius:4px;background:linear-gradient(90deg,#10b981,#e11d63);animation:splashFill 1.5s linear forwards}
.app-logo{display:block;border-radius:19%;box-shadow:0 6px 18px rgba(0,0,0,0.35);flex-shrink:0;object-fit:cover}
.logo-login{width:100px;height:100px;margin:2px auto 8px}
.logo-s2{width:70px;height:70px;margin:0 auto 6px}
.logo-head{width:54px;height:54px}
.logo-adm{width:44px;height:44px}
@keyframes splashLogoIn{from{opacity:0;transform:scale(0.84)}to{opacity:1;transform:scale(1)}}
@keyframes splashFill{to{width:100%}}

.card{width:100%;max-width:520px;background:var(--card-bg);backdrop-filter:blur(14px);border:1px solid var(--card-border);border-radius:22px;padding:28px;box-shadow:var(--shadow);position:relative}
.wide{max-width:1200px}
h1{margin:4px 0;text-align:center;font-size:28px;color:var(--text-main)}
.sub{text-align:center;color:var(--text-sub);font-size:15px;margin-bottom:18px}
.tabs{display:flex;gap:4px;background:var(--inp-bg);border:1px solid var(--panel-border);border-radius:12px;padding:5px;margin-bottom:16px}
.tab{flex:1;text-align:center;padding:10px 6px;border-radius:9px;cursor:pointer;font-weight:700;color:var(--text-muted);font-size:14px}
.tab.active{background:#10b981;color:#032212}
.tab.admin-tab.active{background:linear-gradient(135deg,#f59e0b,#d97706);color:#0f172a}
input,select,textarea{width:100%;padding:12px 14px;margin:5px 0 12px;border-radius:10px;border:1px solid var(--inp-border);background:var(--inp-bg);color:var(--text-main);font-size:15px}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.row4{display:grid;grid-template-columns:2.1fr 0.8fr 1.5fr 1.2fr;gap:10px;align-items:end}
button{width:100%;padding:14px;border:none;border-radius:12px;background:#10b981;color:#032212;font-weight:800;cursor:pointer;font-size:16px}
button:hover{filter:brightness(1.07)}
.sec{background:var(--sec-bg);color:var(--sec-text)}.sm{padding:8px 13px;font-size:13px;width:auto;border-radius:9px;font-weight:700}.del{background:#ef4444;color:#fff}.edit{background:#3b82f6;color:#fff}.wat{background:linear-gradient(135deg,#0284c7,#38bdf8);color:#fff}.adm-btn{background:linear-gradient(135deg,#f59e0b,#d97706);color:#0f172a}
.theme-btn{background:var(--sec-bg);color:var(--sec-text);border:1px solid var(--card-border);padding:8px 13px;font-size:13px;width:auto;border-radius:9px;font-weight:700;cursor:pointer}

.user-hero-header{display:flex;align-items:center;gap:14px;background:var(--panel-bg);border:1px solid var(--panel-border);padding:10px 16px;border-radius:16px}
.user-avatar{width:48px;height:48px;border-radius:14px;background:linear-gradient(135deg,#10b981,#059669);color:#032212;font-size:21px;font-weight:900;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 16px rgba(16,185,129,0.35);flex-shrink:0;text-transform:uppercase}
.user-greeting-top{font-size:12px;font-weight:700;color:#10b981;letter-spacing:0.3px}
.user-name-title{font-size:20px;font-weight:900;color:var(--text-main);line-height:1.2;margin:1px 0 5px}
.user-chips{display:flex;gap:6px;flex-wrap:wrap}
.uchip{font-size:11px;font-weight:800;padding:3px 9px;border-radius:7px;background:var(--sub-bg);border:1px solid var(--panel-border);color:var(--text-sub);display:inline-flex;align-items:center;gap:4px}
.uchip.sport{border-color:rgba(56,189,248,0.45);color:#38bdf8;background:rgba(56,189,248,0.1)}
.uchip.goal{border-color:rgba(16,185,129,0.45);color:#10b981;background:rgba(16,185,129,0.1)}
.uchip.stage{border-color:rgba(245,158,11,0.45);color:#f59e0b;background:rgba(245,158,11,0.1)}

.coach-banner{background:rgba(245,158,11,0.14);border:1px solid #f59e0b;border-radius:14px;padding:11px 15px;margin-top:12px;display:flex;align-items:center;gap:10px;font-size:14px}

.date-pill{display:flex;align-items:center;gap:5px;background:var(--panel-bg);padding:4px 6px;border-radius:11px;border:1px solid var(--panel-border)}
.date-trigger{display:flex;align-items:center;gap:5px;background:var(--inp-bg);border:1px solid var(--inp-border);border-radius:8px;padding:4px 9px;cursor:pointer}
.date-trigger:hover{border-color:#10b981}
.date-trigger input[type="date"]{width:auto;margin:0;padding:1px 2px;font-size:13px;font-weight:800;border:none;background:transparent;color:var(--text-main);cursor:pointer;outline:none}
body:not(.light) .date-trigger input[type="date"]::-webkit-calendar-picker-indicator{filter:invert(1);cursor:pointer}

.save-banner{background:rgba(16,185,129,0.16);border:1px solid #10b981;color:#10b981;padding:10px 14px;border-radius:12px;font-size:14px;font-weight:700;margin-top:12px;display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}

.timer-pill{display:inline-flex;align-items:center;gap:6px;background:rgba(249,115,22,0.15);border:1px solid #f97316;color:#f97316;padding:3px 9px;border-radius:8px;font-size:11px;font-weight:800}
.timer-pill.expired{background:rgba(239,68,68,0.16);border-color:#ef4444;color:#ef4444}

.hero-badges{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:16px;text-align:center}
.hbadge{background:var(--panel-bg);border:1px solid var(--panel-border);border-radius:12px;padding:10px 6px;font-size:12px;font-weight:700;color:var(--text-sub)}
.hbadge span{display:block;font-size:20px;margin-bottom:3px}

.top-journey{display:grid;grid-template-columns:1.25fr 1.1fr;gap:12px;margin:12px 0 14px}
.streak-box,.evo-box{background:var(--panel-bg);border:1px solid var(--panel-border);border-radius:16px;padding:12px 14px}
.streak-days{display:grid;grid-template-columns:repeat(7,1fr);gap:6px;margin-top:8px}
.sday{background:var(--sub-bg);border:1px solid var(--panel-border);border-radius:11px;padding:7px 4px;text-align:center;cursor:pointer;position:relative}
.sday:hover{transform:translateY(-2px);border-color:#f97316}
.sday.lit{background:linear-gradient(180deg,rgba(249,115,22,0.32),rgba(234,88,12,0.12));border-color:#f97316;box-shadow:0 0 14px rgba(249,115,22,0.38)}
.sday.hasdata{border-color:#10b981;background:linear-gradient(180deg,rgba(16,185,129,0.18),var(--sub-bg))}
.sday.over{background:linear-gradient(180deg,rgba(239,68,68,0.22),rgba(127,29,29,0.10));border-color:#ef4444}
.sday.selected{outline:2px solid #38bdf8}
.sday .flame{font-size:21px;line-height:1.1;display:block;min-height:23px}
.sday .empty-slot{width:21px;height:21px;border-radius:50%;border:2px dashed var(--inp-border);margin:1px auto;display:block}
.sday .dnum{font-size:11px;font-weight:800;color:var(--text-main);margin-top:3px;display:block}
.sday .dname{font-size:10px;font-weight:600;color:var(--text-muted);display:block}
.sday .dcal{font-size:9px;font-weight:800;color:#10b981;display:block;margin-top:1px}
.streak-pop{margin-top:8px;padding:8px 12px;background:var(--sub-bg);border:1px solid #f97316;border-radius:10px;font-size:13px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px}

.evo-stages{display:grid;grid-template-columns:repeat(5,1fr);gap:7px;margin-top:9px}
.estage{background:var(--sub-bg);border:1px solid var(--panel-border);border-radius:13px;padding:7px 4px 8px;text-align:center;opacity:0.52;position:relative;overflow:hidden}
.estage.unlocked{opacity:1;border-color:rgba(16,185,129,0.65);background:linear-gradient(180deg,rgba(16,185,129,0.13),var(--sub-bg))}
.estage.current{opacity:1;border:2px solid #f59e0b;background:linear-gradient(180deg,rgba(245,158,11,0.22),var(--sub-bg));box-shadow:0 4px 16px rgba(245,158,11,0.32);transform:translateY(-2px)}
.estage .mood-tag{font-size:15px;line-height:1;padding:2px 6px;border-radius:7px;display:inline-block;margin-bottom:3px;background:rgba(148,163,184,0.14)}
.estage.current .mood-tag{background:rgba(245,158,11,0.22)}
.estage svg{width:54px;height:66px;display:block;margin:0 auto 3px;filter:drop-shadow(0 3px 5px rgba(0,0,0,0.35))}
.estage .elbl{font-size:11px;font-weight:900;display:block;color:var(--text-main)}
.estage .esub{font-size:10px;font-weight:700;color:var(--text-sub);display:block;margin-top:1px}

.dash-layout{display:grid;grid-template-columns:300px 1fr;gap:16px;align-items:start}
@media(max-width:960px){.top-journey,.dash-layout{grid-template-columns:1fr}}

.fancy-water{background:linear-gradient(160deg,rgba(2,132,199,0.22),var(--panel-bg) 65%);border:1px solid #0284c7;border-radius:18px;padding:18px;margin-bottom:14px;position:relative;overflow:hidden}
.water-ring-wrap{display:flex;align-items:center;gap:14px;margin:12px 0}
.water-orb{width:76px;height:76px;border-radius:50%;border:3px solid #38bdf8;background:var(--sub-bg);position:relative;overflow:hidden;flex-shrink:0;display:flex;align-items:center;justify-content:center;box-shadow:0 0 18px rgba(56,189,248,0.3)}
.water-wave{position:absolute;left:0;right:0;bottom:0;background:linear-gradient(180deg,#38bdf8,#0284c7);transition:height 0.4s ease;opacity:0.85}
.water-orb span{position:relative;z-index:2;font-weight:900;font-size:16px;color:#fff;text-shadow:0 1px 4px #000}

.fancy-weight{background:linear-gradient(160deg,rgba(16,185,129,0.18),var(--panel-bg) 65%);border:1px solid #10b981;border-radius:18px;padding:18px}
.w-hero{display:flex;justify-content:space-between;align-items:center;background:var(--sub-bg);padding:12px 14px;border-radius:13px;border:1px solid var(--panel-border);margin:10px 0}
.w-badge{padding:4px 9px;border-radius:8px;font-size:12px;font-weight:800;background:rgba(16,185,129,0.18);color:#10b981}
.wlist{max-height:145px;overflow-y:auto;margin-top:8px;font-size:13px}
.wrow{display:flex;justify-content:space-between;padding:6px 8px;border-bottom:1px dashed var(--panel-border)}

.sgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:14px}
.sbox{background:var(--panel-bg);padding:16px 12px;border-radius:16px;text-align:center;border:2px solid var(--panel-border)}
.sbox span{display:block;font-size:12px;font-weight:700;color:var(--text-sub);letter-spacing:0.5px;margin-bottom:5px}
.sbox b{font-size:27px;font-weight:900;letter-spacing:-0.5px}

.macros{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;text-align:center;margin-bottom:16px}
.m{padding:13px 6px;border-radius:14px;background:var(--sub-bg);border:1px solid var(--panel-border)}
.m .mtitle{font-size:12px;font-weight:800;letter-spacing:0.5px;margin-bottom:5px}
.m .mval{font-size:22px;font-weight:900;color:var(--text-main)}
.m .msub{font-size:12px;color:var(--text-muted);margin-top:3px;font-weight:600}

@media(max-width:720px){.row4,.sgrid,.macros,.mgrid{grid-template-columns:1fr}}

.panel{background:var(--panel-bg);border:1px solid var(--panel-border);border-radius:16px;padding:16px;margin-bottom:16px}
.quick-bar{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-bottom:10px;padding:8px 10px;background:var(--sub-bg);border:1px dashed #10b981;border-radius:11px}
.qchip{background:rgba(16,185,129,0.16);border:1px solid #10b981;color:var(--text-main);padding:4px 10px;border-radius:20px;font-size:12px;font-weight:700;cursor:pointer;width:auto}
.qchip:hover{background:#10b981;color:#032212}

.prev-box{background:var(--prev-bg);border:2px solid #10b981;border-radius:14px;padding:13px;margin-bottom:13px}
.prev-head{font-size:14px;color:var(--text-sub);margin-bottom:9px;text-align:center}
.prev-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;text-align:center}
@media(max-width:650px){.prev-grid{grid-template-columns:repeat(2,1fr)}}
.pcard{background:var(--prev-card);padding:10px 6px;border-radius:10px;border:1px solid var(--panel-border)}
.pcard span{display:block;font-size:11px;font-weight:800;margin-bottom:4px}
.pcard b{font-size:20px;font-weight:900}

.mgrid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.mcard{background:var(--panel-bg);border:1px solid var(--panel-border);border-radius:16px;padding:15px}
.mhead{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--panel-border);padding-bottom:8px;margin-bottom:10px;font-size:16px}
.mitem{display:flex;justify-content:space-between;align-items:center;padding:8px 0;border-bottom:1px dashed var(--panel-border);font-size:14px}
.online-item{display:flex;justify-content:space-between;align-items:center;padding:9px 11px;background:var(--panel-bg);border-radius:9px;margin-top:7px;font-size:13px;border:1px solid var(--panel-border)}
.badge{display:inline-block;padding:2px 6px;border-radius:5px;font-size:10px;font-weight:800;margin-left:6px;background:#10b981;color:#032212}
.badge.web{background:#3b82f6;color:#fff}

.modal-backdrop{position:fixed;inset:0;background:rgba(0,0,0,0.72);backdrop-filter:blur(6px);z-index:50;display:flex;justify-content:center;align-items:center;padding:16px}
.modal-card{width:100%;max-width:680px;background:var(--card-bg);border:1px solid var(--card-border);border-radius:20px;padding:24px;box-shadow:var(--shadow);max-height:90vh;overflow-y:auto}
.pstat-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:14px 0}
.pstat{background:var(--panel-bg);border:1px solid var(--panel-border);border-radius:12px;padding:12px;text-align:center}
.pstat span{display:block;font-size:11px;color:var(--text-muted);font-weight:700}
.pstat b{font-size:18px;color:var(--text-main)}
.hist-row{background:var(--panel-bg);border:1px solid var(--panel-border);border-radius:12px;padding:12px 14px;margin-bottom:9px}
.hist-row.lit{border-color:#f97316;background:linear-gradient(90deg,rgba(249,115,22,0.14),var(--panel-bg))}
.hist-foods{margin-top:6px;padding-top:6px;border-top:1px dashed var(--panel-border);font-size:12px;color:var(--text-sub);line-height:1.5}

.mini-bars{display:flex;align-items:flex-end;gap:4px;height:110px;padding:10px;background:var(--panel-bg);border:1px solid var(--panel-border);border-radius:12px;margin:10px 0}
.mbar{flex:1;background:#38bdf8;border-radius:4px 4px 0 0;min-height:4px;position:relative;cursor:pointer}
.mbar.lit{background:#10b981}
.mbar.over{background:#ef4444}

.adm-kpi-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:14px 0}
@media(max-width:850px){.adm-kpi-grid{grid-template-columns:repeat(2,1fr)}}
.adm-kpi{background:var(--panel-bg);border:1px solid var(--panel-border);border-radius:15px;padding:15px;text-align:center}
.adm-kpi span{display:block;font-size:12px;font-weight:700;color:var(--text-muted);margin-bottom:4px}
.adm-kpi b{font-size:25px;font-weight:900}
.table-wrap{overflow-x:auto;background:var(--panel-bg);border:1px solid var(--panel-border);border-radius:16px;padding:10px}
table.adm-tbl{width:100%;border-collapse:collapse;font-size:14px;text-align:left}
table.adm-tbl th{padding:12px 10px;border-bottom:2px solid var(--panel-border);color:var(--text-muted);font-size:12px;letter-spacing:0.4px;text-transform:uppercase;white-space:nowrap}
table.adm-tbl td{padding:12px 10px;border-bottom:1px solid var(--panel-border);vertical-align:middle}
table.adm-tbl tr:hover td{background:rgba(16,185,129,0.06)}
.pill-status{display:inline-block;padding:4px 9px;border-radius:8px;font-size:12px;font-weight:800;white-space:nowrap}
.pill-ok{background:rgba(16,185,129,0.18);color:#10b981;border:1px solid #10b981}
.pill-low{background:rgba(56,189,248,0.16);color:#38bdf8;border:1px solid #38bdf8}
.pill-over{background:rgba(239,68,68,0.18);color:#ef4444;border:1px solid #ef4444}
.pill-empty{background:rgba(148,163,184,0.15);color:var(--text-muted);border:1px solid var(--panel-border)}

/* MOBİL BARKOD GİRİŞ KUTUSU */
.barcode-manual-row{display:flex;gap:8px;margin-top:12px;align-items:stretch}
.barcode-manual-row input{margin:0;flex:1;min-width:0;font-size:16px}
.barcode-manual-row button{width:auto;white-space:nowrap;padding:0 16px;font-size:14px}

/* SAĞ ALT YAPAY ZEKA AMBLEMİ & SOHBET */
#ai_fab{
  position:fixed;right:22px;bottom:22px;z-index:120;
  width:64px;height:64px;border-radius:50%;padding:0;
  background:linear-gradient(135deg,#6366f1,#8b5cf6 50%,#ec4899);
  color:#fff;border:2px solid rgba(255,255,255,0.45);
  box-shadow:0 10px 28px rgba(139,92,246,0.55),0 0 0 0 rgba(139,92,246,0.5);
  display:flex;align-items:center;justify-content:center;cursor:pointer;
  animation:aiPulse 2.4s infinite;
}
#ai_fab:hover{transform:scale(1.08) rotate(6deg)}
#ai_fab svg{width:30px;height:30px}
@keyframes aiPulse{
  0%{box-shadow:0 10px 28px rgba(139,92,246,0.55),0 0 0 0 rgba(139,92,246,0.45)}
  70%{box-shadow:0 10px 28px rgba(139,92,246,0.55),0 0 0 14px rgba(139,92,246,0)}
  100%{box-shadow:0 10px 28px rgba(139,92,246,0.55),0 0 0 0 rgba(139,92,246,0)}
}
#ai_chat_box{
  position:fixed;right:22px;bottom:98px;z-index:125;
  width:min(380px,calc(100vw - 32px));height:500px;max-height:74vh;
  background:var(--card-bg);backdrop-filter:blur(16px);
  border:1px solid rgba(139,92,246,0.55);border-radius:20px;
  box-shadow:0 20px 50px rgba(0,0,0,0.65);
  display:flex;flex-direction:column;overflow:hidden;
}
.ai-head{background:linear-gradient(135deg,#6366f1,#8b5cf6);color:#fff;padding:12px 14px;display:flex;align-items:center;justify-content:space-between;gap:8px}
.ai-head b{font-size:15px;display:flex;align-items:center;gap:6px}
.ai-close{background:rgba(255,255,255,0.2);color:#fff;border:none;border-radius:8px;width:30px;height:30px;padding:0;font-size:15px;cursor:pointer}
.ai-msgs{flex:1;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:9px}
.ai-msg{padding:10px 12px;border-radius:13px;font-size:13.5px;line-height:1.45;white-space:pre-wrap;max-width:90%}
.ai-msg.bot{background:var(--panel-bg);border:1px solid var(--panel-border);align-self:flex-start;color:var(--text-main)}
.ai-msg.usr{background:linear-gradient(135deg,#6366f1,#8b5cf6);color:#fff;align-self:flex-end}
.ai-quick{display:flex;gap:5px;flex-wrap:wrap;padding:6px 10px;border-top:1px solid var(--panel-border);background:var(--sub-bg)}
.ai-qbtn{width:auto;padding:5px 9px;font-size:11px;font-weight:700;border-radius:14px;background:rgba(139,92,246,0.16);border:1px solid rgba(139,92,246,0.45);color:var(--text-main)}
.ai-qbtn:hover{background:#8b5cf6;color:#fff}
.ai-input-row{display:flex;gap:6px;padding:9px 10px;border-top:1px solid var(--panel-border);background:var(--panel-bg)}
.ai-input-row input{margin:0;padding:9px 11px;font-size:13px}
.ai-input-row button{width:auto;padding:0 14px;font-size:13px;background:linear-gradient(135deg,#6366f1,#8b5cf6);color:#fff}

.hidden{display:none !important}
</style></head><body><div class="bg" id="bg"></div><div class="ov"></div>

<!-- 0. AÇILIŞ LOGO EKRANI -->
<div id="splash">
  <img src="data:image/webp;base64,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" alt="DiyetLover">
  <div class="splash-bar"><i></i></div>
</div>

<!-- 1. GİRİŞ EKRANI -->
<div class="card hidden" id="s1">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
    <span style="font-size:12px;font-weight:800;color:#10b981;letter-spacing:0.6px">🥗 AKILLI BESLENME & FORM TAKİP SİSTEMİ</span>
    <button class="theme-btn" onclick="toggleTheme()">☀️ Aydınlık Tema</button>
  </div>
  <img class="app-logo logo-login" id="login_hero_icon" alt="DiyetLover">
  <h1>DiyetLover</h1>
  <div class="sub" id="login_sub">Öğrenci & Yönetici Form Takip Platformu</div>

  <div class="hero-badges">
    <div class="hbadge"><span>📅</span>Günlük Kalori Takibi</div>
    <div class="hbadge"><span>📷</span>Barkod Tarama</div>
    <div class="hbadge"><span>✨</span>Gemini AI Asistan</div>
  </div>

  <div class="tabs">
    <div id="t1" class="tab active" onclick="sm('login')">Öğrenci Girişi</div>
    <div id="t2" class="tab" onclick="sm('reg')">Kayıt Ol</div>
    <div id="t3" class="tab admin-tab" onclick="sm('admin')">🛡️ Yönetici Girişi</div>
  </div>

  <form id="user_auth_form" autocomplete="off" onsubmit="event.preventDefault();auth()">
    <input type="text" style="display:none" autocomplete="username">
    <input type="password" style="display:none" autocomplete="new-password">
    <input id="u" name="dl_user_field" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" placeholder="Öğrenci Kullanıcı Adınız">
    <input id="p" name="dl_pass_field" type="password" autocomplete="new-password" placeholder="Şifreniz">
    <button id="ab" type="submit">Öğrenci Girişi Yap →</button>
  </form>

  <form id="admin_auth_form" class="hidden" autocomplete="off" onsubmit="event.preventDefault();adminLogin()">
    <div style="background:rgba(245,158,11,0.14);border:1px solid #f59e0b;border-radius:11px;padding:10px 12px;font-size:13px;color:var(--text-sub);margin-bottom:10px">
      🛡️ <b>Yönetici & Antrenör Paneli:</b> Tüm öğrencilerinizin günlük kalori alımını, güncel kilosunu ve form durumunu görüntülemek için yönetici şifresini girin.
    </div>
    <input id="adm_pass" type="password" autocomplete="new-password" placeholder="Yönetici Şifresi">
    <button type="submit" class="adm-btn">🛡️ Yönetici Paneline Giriş Yap →</button>
  </form>

  <div id="e1" style="color:#ef4444;text-align:center;margin-top:10px;font-size:14px"></div>
</div>

<!-- 2. ÖĞRENCİ PROFİL & HEDEF FORMU -->
<div class="card hidden" id="s2">
  <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px">
    <button class="sec sm" onclick="goHome()">🏠 İlk Girişe Dön</button>
    <button class="theme-btn" onclick="toggleTheme()">☀️ Aydınlık Tema</button>
  </div>
  <img class="app-logo logo-s2" alt="DiyetLover">
  <h1 id="wt">Profil Bilgileri</h1>
  <div class="sub">BMR ve Günlük Kalori Hedefi Hesaplama</div>
  <div class="row"><input id="w" type="number" step="0.1" placeholder="Kilo (kg)"><input id="h" type="number" placeholder="Boy (cm)"></div>
  <div class="row"><input id="a" type="number" placeholder="Yaş"><select id="g"><option value="male">Erkek</option><option value="female">Kadın</option></select></div>
  <select id="act"><option value="1.2">Hareketsiz</option><option value="1.375">Az Hareketli</option><option value="1.55" selected>Orta Hareketli</option><option value="1.725">Çok Hareketli</option></select>
  <div class="row"><select id="pr"><option>Fitness</option><option>Futbol</option><option>Atletizm</option><option>Standart</option></select>
  <select id="gl"><option value="lose">Kilo Verme</option><option value="maintain" selected>Kilo Koruma</option><option value="gain">Kilo Alma</option></select></div>
  <button onclick="save()">Hesapla ve Kaydet</button>
  <button id="back-dash-btn" class="sec hidden" style="margin-top:8px" onclick="s2.classList.add('hidden');s3.classList.remove('hidden')">← Takip Ekranına Dön</button>
  <div id="e2" style="color:#ef4444;text-align:center;margin-top:8px"></div>
</div>

<!-- 3. ÖĞRENCİ (MÜŞTERİ) PANELİ -->
<div class="card wide hidden" id="s3">
  <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px">
    <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap">
    <img class="app-logo logo-head" alt="DiyetLover">
    <div class="user-hero-header">
      <div class="user-avatar" id="u_avatar">U</div>
      <div>
        <div class="user-greeting-top">✨ Hoş Geldin, Öğrenci Paneli</div>
        <div class="user-name-title" id="du">Kullanıcı</div>
        <div class="user-chips" id="dm_chips"></div>
      </div>
    </div>
    </div>

    <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
      <div class="date-pill">
        <button class="sec sm" style="padding:5px 9px;font-size:12px" onclick="goPrevDay()">◀ Önceki Gün</button>
        <div class="date-trigger" onclick="openDatePicker()">
          <span style="font-size:13px">📅</span>
          <input type="date" id="sel_date" onchange="onDateChange()" onclick="event.stopPropagation()">
        </div>
        <button class="sm" style="padding:5px 9px;font-size:12px" onclick="goNextDay()">Sonraki Gün ▶</button>
      </div>
      <button class="theme-btn" onclick="toggleTheme()">☀️ Aydınlık Tema</button>
      <button class="sec sm" onclick="openWeeklyReportModal()">📊 Rapor & Analiz</button>
      <button class="sec sm" onclick="exportStudentReport()">📥 Besin Geçmişini İndir</button>
      <button class="edit sm" onclick="openProfileModal()">👤 Profilim & Özet</button>
      <button class="del sm" onclick="goHome()">🏠 İlk Girişe Dön</button>
    </div>
  </div>

  <div id="coach_note_banner" class="coach-banner hidden">
    <span style="font-size:22px">📌</span>
    <div>
      <b style="color:#f59e0b">Yönetici / Antrenör Notu:</b>
      <span id="coach_note_text" style="margin-left:6px"></span>
    </div>
  </div>

  <div class="top-journey">
    <div class="streak-box">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap">
        <b style="font-size:15px">🔥 1 Haftalık Seri Geçmişi <span id="streak_count" style="color:#f97316;font-size:13px">(0/7)</span></b>
        <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">
          <span id="timer_24h" class="timer-pill">⏳ 24s 00dk</span>
          <button class="sec sm" style="padding:4px 10px;font-size:12px;border:1px solid #f97316" onclick="openFlameHistoryModal()">📜 Tüm Günler (<span id="total_flames_badge">0</span>)</button>
        </div>
      </div>
      <div id="streak_24h_note" style="font-size:11px;color:var(--text-muted);margin-top:3px">Her gün ayrı kaydedilir; kutulara basarak o günün besin ve kalorisine dönebilirsin.</div>
      <div class="streak-days" id="streak_days"></div>
      <div class="streak-pop hidden" id="streak_pop"></div>
    </div>

    <div class="evo-box">
      <div style="display:flex;justify-content:space-between;align-items:center">
        <b style="font-size:15px">🏆 3 Aylık Dönüşüm Serüveni</b>
        <span id="evo_badge" style="font-size:12px;font-weight:800;color:#10b981">1. Gün • Başlangıç</span>
      </div>
      <div style="font-size:11px;color:var(--text-muted);margin-top:2px">Tarih ilerledikçe formun ve motivasyonun adım adım zirveye taşınır</div>
      <div class="evo-stages" id="evo_stages"></div>
    </div>
  </div>

  <div class="dash-layout">
    <div>
      <div class="fancy-water">
        <div style="display:flex;justify-content:space-between;align-items:center">
          <b style="font-size:17px">💧 Günlük Su Takibi</b>
          <span id="w_pct_badge" style="background:#0284c7;color:#fff;padding:3px 9px;border-radius:8px;font-size:12px;font-weight:800">0%</span>
        </div>
        <div class="water-ring-wrap">
          <div class="water-orb">
            <div class="water-wave" id="w_wave" style="height:0%"></div>
            <span id="w_pct">0%</span>
          </div>
          <div>
            <div style="font-size:24px;font-weight:900;color:#38bdf8"><span id="w_cur">0</span> ml</div>
            <div style="font-size:13px;color:var(--text-sub);font-weight:600">Hedef: <b id="w_goal">2500</b> ml</div>
            <div style="font-size:12px;color:var(--text-muted);margin-top:2px" id="w_glasses">0.0 Bardak içildi</div>
          </div>
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px">
          <button class="wat sm" style="width:100%" onclick="addWater(200)">🥛 +1 Bardak (200ml)</button>
          <button class="wat sm" style="width:100%" onclick="addWater(500)">🧴 +1 Şişe (500ml)</button>
        </div>
        <button class="sec sm" style="width:100%;margin-top:7px" onclick="addWater(-200)">↩ 200 ml Geri Al</button>
      </div>

      <div class="fancy-weight">
        <div style="display:flex;justify-content:space-between;align-items:center">
          <b style="font-size:17px">⚖️ Güncel Kilo</b>
          <span class="w-badge" id="w_diff">Başlangıç</span>
        </div>
        <div class="w-hero">
          <div>
            <span style="font-size:12px;color:var(--text-muted);display:block;font-weight:700">SON TARTIM</span>
            <b id="cur_weight_big" style="font-size:28px;font-weight:900;color:#10b981">-- kg</b>
          </div>
          <div style="text-align:right">
            <span style="font-size:12px;color:var(--text-muted);display:block;font-weight:700">HEDEF</span>
            <b id="goal_label_short" style="font-size:14px;color:var(--text-main)">Kilo Koruma</b>
          </div>
        </div>
        <div style="display:flex;gap:7px">
          <input id="new_w" type="number" step="0.1" placeholder="Yeni kilo (Örn: 81.2)" style="margin:0">
          <button class="sm" style="white-space:nowrap;padding:0 14px" onclick="logWeight()">Güncelle</button>
        </div>
        <div class="wlist" id="weight_hist"></div>
      </div>
    </div>

    <div>
      <div class="sgrid">
        <div class="sbox"><span>GÜNLÜK HEDEF</span><b id="rc">0 kcal</b></div>
        <div class="sbox" style="border-color:#3b82f6"><span>ALINAN KALORİ</span><b id="rtaken" style="color:#3b82f6">0 kcal</b></div>
        <div class="sbox" style="border-color:#10b981"><span>KALAN KALORİ</span><b id="rrem" style="color:#10b981">0 kcal</b></div>
      </div>

      <div class="macros">
        <div class="m" style="border-bottom:4px solid #3b82f6">
          <div class="mtitle" style="color:#3b82f6">PROTEİN</div>
          <div class="mval" id="mp">0g</div>
          <div class="msub" id="mp_t">Hedef: 0g</div>
        </div>
        <div class="m" style="border-bottom:4px solid #f97316">
          <div class="mtitle" style="color:#f97316">KARBONHİDRAT</div>
          <div class="mval" id="mc">0g</div>
          <div class="msub" id="mc_t">Hedef: 0g</div>
        </div>
        <div class="m" style="border-bottom:4px solid #eab308">
          <div class="mtitle" style="color:#eab308">YAĞ</div>
          <div class="mval" id="mf">0g</div>
          <div class="msub" id="mf_t">Hedef: 0g</div>
        </div>
        <div class="m" style="border-bottom:4px solid #ef4444">
          <div class="mtitle" style="color:#ef4444">ŞEKER</div>
          <div class="mval" id="ms">0g</div>
          <div class="msub" id="ms_t">Limit: &lt;0g</div>
        </div>
      </div>

      <div class="panel">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:8px">
          <b style="font-size:17px">🍽️ Yediğin Besini ve Ölçüsünü Seç <span id="active_date_lbl" style="color:#10b981;font-size:14px"></span></b>
          <div style="display:flex;gap:8px;flex-wrap:wrap">
            <button class="adm-btn sm" onclick="openBarcodeModal()">📷 Barkod Okut</button>
            <button class="edit sm" onclick="toggleOnlinePanel()">🔍 İnternetten Marka/Besin Bul veya Kendin Ekle</button>
          </div>
        </div>

        <div id="quick_foods_bar" class="quick-bar hidden"></div>

        <div id="nfb" class="hidden" style="background:var(--sub-bg);padding:14px;border-radius:12px;margin-bottom:14px;border:1px solid #3b82f6">
          <div style="font-size:14px;color:#3b82f6;font-weight:700;margin-bottom:8px">1. Marka veya Besin Ara (Büyük/Küçük Harf Farketmez, Yazınca Anında Çıkar):</div>
          <div style="display:flex;gap:8px">
            <input id="oq" placeholder="Örn: eti, ülker, pınar, torku, içim, sütaş, pirinç patlağı..." oninput="onOnlineInput()" onkeydown="if(event.key==='Enter')searchOnline(true)" style="margin:0">
            <button class="edit sm" style="white-space:nowrap;padding:0 16px;font-size:14px" onclick="searchOnline(true)">İnternette Ara</button>
          </div>
          <div id="ores" style="max-height:220px;overflow-y:auto;margin-top:6px"></div>

          <div style="border-top:1px solid var(--panel-border);margin:12px 0 8px;padding-top:10px;font-size:14px;color:#10b981;font-weight:700">2. Veya 100g Değerlerini Kendin Yazarak Ekle:</div>
          <div class="row"><input id="nfn" placeholder="Besin / Marka Adı"><input id="nfc" type="number" placeholder="100g Kalorisi (kcal)"></div>
          <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px"><input id="nfp" type="number" placeholder="Protein (g)"><input id="nfcb" type="number" placeholder="Karb (g)"><input id="nff" type="number" placeholder="Yağ (g)"><input id="nfs" type="number" placeholder="Şeker (g)"></div>
          <button onclick="addFood()">Listeye Kaydet</button>
        </div>

        <input id="fsearch" placeholder="🔎 Yüklü besinler ve markalar içinde ara (örn: eti, ülker, pınar, tavuk, ekmek)..." oninput="filterFoods()" style="margin-bottom:8px;border-color:#10b981">
        <div class="row4">
          <div><label style="font-size:13px;color:var(--text-sub);font-weight:600">Besin Seç</label><select id="sf" onchange="prev()"></select></div>
          <div><label style="font-size:13px;color:var(--text-sub);font-weight:600">Miktar / Adet</label><input id="ig" type="number" value="100" min="0.1" step="any" oninput="prev()" style="font-weight:700;font-size:16px"></div>
          <div>
            <label style="font-size:13px;color:var(--text-sub);font-weight:600">Ölçü Birimi</label>
            <select id="sunit" onchange="onUnitChange()">
              <option value="1" data-label="Gram">Gram (g)</option>
              <option value="200" data-label="Su Bardağı">1 Su Bardağı (200g)</option>
              <option value="100" data-label="Çay Bardağı">1 Çay Bardağı (100g)</option>
              <option value="15" data-label="Yemek Kaşığı">1 Yemek Kaşığı (15g)</option>
              <option value="7" data-label="Tatlı Kaşığı">1 Tatlı Kaşığı (7g)</option>
              <option value="200" data-label="Kepçe">1 Kepçe (200g)</option>
              <option value="250" data-label="Kase / Porsiyon">1 Kase / Tabak (250g)</option>
              <option value="30" data-label="Dilim">1 Dilim (30g)</option>
              <option value="60" data-label="Çeyrek Ekmek">Çeyrek Ekmek (60g)</option>
              <option value="125" data-label="Yarım Ekmek">Yarım Ekmek (125g)</option>
              <option value="60" data-label="Adet (Orta Boy)">1 Adet / Yumurta (60g)</option>
              <option value="100" data-label="Avuç İçi">1 Avuç İçi (100g)</option>
            </select>
          </div>
          <div><label style="font-size:13px;color:var(--text-sub);font-weight:600">Öğün Seç</label><select id="sm_meal"><option>Kahvaltı</option><option>Öğle Yemeği</option><option>Akşam Yemeği</option><option>Aperatif / Diğer</option></select></div>
        </div>

        <div class="prev-box" id="pbar"></div>
        <button onclick="addLog()" style="font-size:17px;padding:15px">➕ Besini Listeye Ekle</button>
      </div>

      <div class="mgrid" id="mgrid"></div>

      <div style="margin-top:14px">
        <button onclick="saveDayExplicit()" style="background:linear-gradient(135deg,#059669,#10b981);color:#fff;font-size:17px;padding:15px;box-shadow:0 8px 20px rgba(16,185,129,0.3)">
          💾 Bu Günün Besinlerini Kaydet
        </button>
        <div id="save_banner" class="save-banner hidden">
          <span id="save_banner_txt">✅ Kaydedildi</span>
          <span style="font-size:12px;color:var(--text-sub)">Her gün ayrı kaydedilir; geri dönünce bu gün açılır.</span>
        </div>
      </div>
    </div>
  </div>

  <div style="font-size:13px;color:var(--text-muted);text-align:center;margin-top:14px">⚠️ Bu uygulama tıbbi tavsiye değildir. (Bazal Metabolizma Hızı: <b id="rb" style="color:var(--text-main)">0</b> kcal)</div>
</div>

<!-- 4. YÖNETİCİ PANELİ -->
<div class="card wide hidden" id="s4">
  <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;border-bottom:1px solid var(--panel-border);padding-bottom:14px">
    <div>
      <div style="display:flex;align-items:center;gap:10px">
        <img class="app-logo logo-adm" alt="DiyetLover">
        <span style="background:#f59e0b;color:#0f172a;padding:3px 9px;border-radius:7px;font-size:12px;font-weight:900">🛡️ YÖNETİCİ KONTROL MERKEZİ</span>
        <span id="adm_date_badge" style="color:#10b981;font-weight:800;font-size:14px"></span>
      </div>
      <h1 style="text-align:left;font-size:25px;margin-top:4px">Öğrenci Form & Kalori Takip Sistemi</h1>
      <div class="sub" style="text-align:left;margin:2px 0 0">Tüm öğrencilerinizin güncel kilosunu, günlük aldığı kaloriyi ve öğün detaylarını canlı izleyin</div>
    </div>

    <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
      <div class="date-pill">
        <button class="sec sm" style="padding:5px 9px;font-size:12px" onclick="admShiftDay(-1)">◀ Önceki Gün</button>
        <div class="date-trigger" onclick="openAdmDatePicker()">
          <span style="font-size:13px">📅</span>
          <input type="date" id="adm_date" onchange="loadAdminDashboard()" onclick="event.stopPropagation()">
        </div>
        <button class="sm" style="padding:5px 9px;font-size:12px" onclick="admShiftDay(1)">Sonraki Gün ▶</button>
      </div>
      <button class="sec sm" onclick="exportAdminReport()">📥 Excel Raporu İndir</button>
      <button class="sec sm" onclick="downloadBackup()">💾 Tüm Verileri Yedekle</button>
      <button class="edit sm" onclick="loadAdminDashboard()">🔄 Yenile</button>
      <button class="theme-btn" onclick="toggleTheme()">☀️ Aydınlık Tema</button>
      <button class="del sm" onclick="goHome()">🚪 Çıkış Yap</button>
    </div>
  </div>

  <div class="adm-kpi-grid" id="adm_kpis"></div>

  <div style="display:flex;gap:10px;margin:12px 0;flex-wrap:wrap;align-items:center">
    <input id="adm_search" placeholder="🔎 Öğrenci adı veya branşa göre filtrele (Örn: Yusuf, Fitness)..." oninput="renderAdminTable()" style="margin:0;flex:1;min-width:240px;border-color:#f59e0b">
    <select id="adm_filter_status" onchange="renderAdminTable()" style="margin:0;width:auto;min-width:200px">
      <option value="all">Tüm Öğrenciler</option>
      <option value="active">Bugün Besin Girenler</option>
      <option value="target_ok">Hedef Kaloriyi Tutturanlar</option>
      <option value="empty">Henüz Giriş Yapmayanlar</option>
    </select>
  </div>

  <div class="table-wrap">
    <table class="adm-tbl">
      <thead>
        <tr>
          <th>Öğrenci</th>
          <th>Branş & Hedef</th>
          <th>Güncel Kilo & Değişim</th>
          <th>Alınan / Hedef Kalori</th>
          <th>Makrolar (P / K / Y)</th>
          <th>Su Tüketimi</th>
          <th>Durum</th>
          <th>İşlem</th>
        </tr>
      </thead>
      <tbody id="adm_tbody"></tbody>
    </table>
  </div>
</div>

<!-- SAĞ ALT YAPAY ZEKA AMBLEMİ & SOHBET KUTUSU -->
<button id="ai_fab" class="hidden" title="DiyetLover Yapay Zeka Asistanı" onclick="toggleAiChat()">
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    <path d="M12 2l2.4 6.6L21 11l-6.6 2.4L12 20l-2.4-6.6L3 11l6.6-2.4L12 2z"/>
    <path d="M19 3l.8 2.2L22 6l-2.2.8L19 9l-.8-2.2L16 6l2.2-.8L19 3z"/>
  </svg>
</button>

<div id="ai_chat_box" class="hidden">
  <div class="ai-head">
    <b>✨ DiyetLover AI Asistan</b>
    <button class="ai-close" onclick="toggleAiChat()">✕</button>
  </div>
  <div class="ai-msgs" id="ai_msgs">
    <div class="ai-msg bot">Merhaba! Bugünkü kalori, makro, su ve kilo verilerine göre sana özel öneriler verebilirim. Ne sormak istersin?</div>
  </div>
  <div class="ai-quick">
    <button type="button" class="ai-qbtn" onclick="askAiQuick('Kalan kalorime göre akşam ne yiyeyim?')">🍽️ Akşam önerisi</button>
    <button type="button" class="ai-qbtn" onclick="askAiQuick('Bugünkü protein ve makro dengem nasıl?')">💪 Makro analizi</button>
    <button type="button" class="ai-qbtn" onclick="askAiQuick('Su tüketimim yeterli mi?')">💧 Su durumu</button>
  </div>
  <div class="ai-input-row">
    <input id="ai_inp" placeholder="Sorunu yaz..." onkeydown="if(event.key==='Enter')sendAiMsg()">
    <button type="button" onclick="sendAiMsg()">Gönder</button>
  </div>
</div>

<!-- YÖNETİCİ: ÖĞRENCİ DETAY İNCELEME & NOT MODALI -->
<div class="modal-backdrop hidden" id="adm_student_modal" onclick="if(event.target===this)closeAdminStudentModal()">
  <div class="modal-card" style="max-width:740px">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--panel-border);padding-bottom:10px">
      <b style="font-size:20px" id="adm_st_title">📋 Öğrenci Form & Beslenme Detayı</b>
      <button class="del sm" onclick="closeAdminStudentModal()">✕ Kapat</button>
    </div>
    <div id="adm_st_body" style="margin-top:12px"></div>
    <button class="sec" style="margin-top:14px" onclick="closeAdminStudentModal()">Kapat</button>
  </div>
</div>

<!-- PROFİL & ÖZET MODALI -->
<div class="modal-backdrop hidden" id="prof_modal" onclick="if(event.target===this)closeProfileModal()">
  <div class="modal-card">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--panel-border);padding-bottom:10px">
      <b style="font-size:20px">👤 Genel Profil & Özet Bilgiler</b>
      <button class="del sm" onclick="closeProfileModal()">✕ Kapat</button>
    </div>
    <div id="prof_modal_body" style="margin-top:12px"></div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:16px">
      <button class="edit" onclick="closeProfileModal();openProfileEdit()">✏️ Ölçüleri & Hedefi Düzenle</button>
      <button class="sec" onclick="closeProfileModal()">Tamam</button>
    </div>
  </div>
</div>

<!-- TÜM GÜNLER / SERİ GEÇMİŞİ DETAY MODALI -->
<div class="modal-backdrop hidden" id="flame_modal" onclick="if(event.target===this)closeFlameHistoryModal()">
  <div class="modal-card">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--panel-border);padding-bottom:10px">
      <b style="font-size:20px">📜 Seri Geçmişi & Kayıtlı Tüm Günler</b>
      <button class="del sm" onclick="closeFlameHistoryModal()">✕ Kapat</button>
    </div>
    <div style="font-size:13px;color:var(--text-sub);margin:10px 0">
      Geçmiş günlerin silinmez; istediğin tarihe tıklayarak o gün girdiğin besinleri ve aldığın kaloriyi doğrudan ekranda açabilirsin.
    </div>
    <div id="flame_modal_body" style="margin-top:10px;max-height:400px;overflow-y:auto"></div>
    <button class="sec" style="margin-top:14px" onclick="closeFlameHistoryModal()">Kapat</button>
  </div>
</div>

<!-- HAFTALIK & AYLIK RAPOR / ANALİZ MODALI -->
<div class="modal-backdrop hidden" id="report_modal" onclick="if(event.target===this)closeWeeklyReportModal()">
  <div class="modal-card">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--panel-border);padding-bottom:10px">
      <b style="font-size:20px">📊 Haftalık & Aylık Beslenme Raporu</b>
      <button class="del sm" onclick="closeWeeklyReportModal()">✕ Kapat</button>
    </div>
    <div class="tabs" style="margin-top:12px">
      <div id="rep_t1" class="tab active" onclick="renderReportTab('week')">Son 7 Gün (Haftalık)</div>
      <div id="rep_t2" class="tab" onclick="renderReportTab('month')">Son 30 Gün (Aylık)</div>
    </div>
    <div id="report_modal_body" style="margin-top:10px"></div>
    <button class="sec" style="margin-top:14px" onclick="closeWeeklyReportModal()">Kapat</button>
  </div>
</div>

<!-- MOBİL UYUMLU BARKOD OKUMA & OTOMATİK KAYDETME MODALI -->
<div class="modal-backdrop hidden" id="barcode_modal" onclick="if(event.target===this)closeBarcodeModal()">
  <div class="modal-card" style="max-width:460px;padding:18px">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--panel-border);padding-bottom:10px">
      <b style="font-size:18px">📷 Barkod Tara & Otomatik Kaydet</b>
      <button class="del sm" onclick="closeBarcodeModal()">✕ Kapat</button>
    </div>

    <div id="barcode_reader" style="width:100%;margin-top:12px;border-radius:14px;overflow:hidden;background:#000;min-height:220px"></div>
    <div id="barcode_status" style="margin-top:10px;font-size:13px;font-weight:700;text-align:center;color:var(--text-sub)">
      Kamerayı ürün barkoduna tut...
    </div>

    <div class="barcode-manual-row">
      <input id="barcode_manual" type="tel" inputmode="numeric" placeholder="Barkod numarasını elle gir..." onkeydown="if(event.key==='Enter')submitManualBarcode()">
      <button type="button" onclick="submitManualBarcode()">Bul & Kaydet</button>
    </div>

    <div id="barcode_not_found" class="hidden" style="margin-top:12px;padding:12px;border-radius:12px;border:1px solid #f59e0b;background:rgba(245,158,11,0.12)">
      <div style="font-size:13px;font-weight:800;color:#f59e0b;margin-bottom:6px">
        Ürün internette bulunamadı. 1 kere kaydet, sonraki okutmalarda direkt gelsin:
      </div>
      <input id="bm_name" placeholder="Ürün / Marka Adı" style="margin:4px 0">
      <div class="row">
        <input id="bm_cal" type="number" step="any" placeholder="100g Kalori (kcal)" style="margin:4px 0">
        <input id="bm_p" type="number" step="any" placeholder="Protein (g)" style="margin:4px 0">
      </div>
      <div class="row">
        <input id="bm_c" type="number" step="any" placeholder="Karb (g)" style="margin:4px 0">
        <input id="bm_f" type="number" step="any" placeholder="Yağ (g)" style="margin:4px 0">
      </div>
      <button style="margin-top:8px" onclick="saveManualBarcodeFood()">💾 Bu Barkodla Kaydet ve Seç</button>
    </div>
  </div>
</div>

<script>
const LOGO_ICON='data:image/webp;base64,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" alt="DiyetLover">
  <div class="splash-bar"><i></i></div>
</div>

<!-- 1. GİRİŞ EKRANI -->
<div class="card hidden" id="s1">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
    <span style="font-size:12px;font-weight:800;color:#10b981;letter-spacing:0.6px">🥗 AKILLI BESLENME & FORM TAKİP SİSTEMİ</span>
    <button class="theme-btn" onclick="toggleTheme()">☀️ Aydınlık Tema</button>
  </div>
  <img class="app-logo logo-login" id="login_hero_icon" alt="DiyetLover">
  <h1>DiyetLover</h1>
  <div class="sub" id="login_sub">Öğrenci & Yönetici Form Takip Platformu</div>

  <div class="hero-badges">
    <div class="hbadge"><span>📅</span>Günlük Kalori Takibi</div>
    <div class="hbadge"><span>📷</span>Barkod Tarama</div>
    <div class="hbadge"><span>✨</span>Gemini AI Asistan</div>
  </div>

  <div class="tabs">
    <div id="t1" class="tab active" onclick="sm('login')">Öğrenci Girişi</div>
    <div id="t2" class="tab" onclick="sm('reg')">Kayıt Ol</div>
    <div id="t3" class="tab admin-tab" onclick="sm('admin')">🛡️ Yönetici Girişi</div>
  </div>

  <form id="user_auth_form" autocomplete="off" onsubmit="event.preventDefault();auth()">
    <input type="text" style="display:none" autocomplete="username">
    <input type="password" style="display:none" autocomplete="new-password">
    <input id="u" name="dl_user_field" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" placeholder="Öğrenci Kullanıcı Adınız">
    <input id="p" name="dl_pass_field" type="password" autocomplete="new-password" placeholder="Şifreniz">
    <button id="ab" type="submit">Öğrenci Girişi Yap →</button>
  </form>

  <form id="admin_auth_form" class="hidden" autocomplete="off" onsubmit="event.preventDefault();adminLogin()">
    <div style="background:rgba(245,158,11,0.14);border:1px solid #f59e0b;border-radius:11px;padding:10px 12px;font-size:13px;color:var(--text-sub);margin-bottom:10px">
      🛡️ <b>Yönetici & Antrenör Paneli:</b> Tüm öğrencilerinizin günlük kalori alımını, güncel kilosunu ve form durumunu görüntülemek için yönetici şifresini girin.
    </div>
    <input id="adm_pass" type="password" autocomplete="new-password" placeholder="Yönetici Şifresi">
    <button type="submit" class="adm-btn">🛡️ Yönetici Paneline Giriş Yap →</button>
  </form>

  <div id="e1" style="color:#ef4444;text-align:center;margin-top:10px;font-size:14px"></div>
</div>

<!-- 2. ÖĞRENCİ PROFİL & HEDEF FORMU -->
<div class="card hidden" id="s2">
  <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px">
    <button class="sec sm" onclick="goHome()">🏠 İlk Girişe Dön</button>
    <button class="theme-btn" onclick="toggleTheme()">☀️ Aydınlık Tema</button>
  </div>
  <img class="app-logo logo-s2" alt="DiyetLover">
  <h1 id="wt">Profil Bilgileri</h1>
  <div class="sub">BMR ve Günlük Kalori Hedefi Hesaplama</div>
  <div class="row"><input id="w" type="number" step="0.1" placeholder="Kilo (kg)"><input id="h" type="number" placeholder="Boy (cm)"></div>
  <div class="row"><input id="a" type="number" placeholder="Yaş"><select id="g"><option value="male">Erkek</option><option value="female">Kadın</option></select></div>
  <select id="act"><option value="1.2">Hareketsiz</option><option value="1.375">Az Hareketli</option><option value="1.55" selected>Orta Hareketli</option><option value="1.725">Çok Hareketli</option></select>
  <div class="row"><select id="pr"><option>Fitness</option><option>Futbol</option><option>Atletizm</option><option>Standart</option></select>
  <select id="gl"><option value="lose">Kilo Verme</option><option value="maintain" selected>Kilo Koruma</option><option value="gain">Kilo Alma</option></select></div>
  <button onclick="save()">Hesapla ve Kaydet</button>
  <button id="back-dash-btn" class="sec hidden" style="margin-top:8px" onclick="s2.classList.add('hidden');s3.classList.remove('hidden')">← Takip Ekranına Dön</button>
  <div id="e2" style="color:#ef4444;text-align:center;margin-top:8px"></div>
</div>

<!-- 3. ÖĞRENCİ (MÜŞTERİ) PANELİ -->
<div class="card wide hidden" id="s3">
  <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px">
    <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap">
    <img class="app-logo logo-head" alt="DiyetLover">
    <div class="user-hero-header">
      <div class="user-avatar" id="u_avatar">U</div>
      <div>
        <div class="user-greeting-top">✨ Hoş Geldin, Öğrenci Paneli</div>
        <div class="user-name-title" id="du">Kullanıcı</div>
        <div class="user-chips" id="dm_chips"></div>
      </div>
    </div>
    </div>

    <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
      <div class="date-pill">
        <button class="sec sm" style="padding:5px 9px;font-size:12px" onclick="goPrevDay()">◀ Önceki Gün</button>
        <div class="date-trigger" onclick="openDatePicker()">
          <span style="font-size:13px">📅</span>
          <input type="date" id="sel_date" onchange="onDateChange()" onclick="event.stopPropagation()">
        </div>
        <button class="sm" style="padding:5px 9px;font-size:12px" onclick="goNextDay()">Sonraki Gün ▶</button>
      </div>
      <button class="theme-btn" onclick="toggleTheme()">☀️ Aydınlık Tema</button>
      <button class="sec sm" onclick="openWeeklyReportModal()">📊 Rapor & Analiz</button>
      <button class="sec sm" onclick="exportStudentReport()">📥 Besin Geçmişini İndir</button>
      <button class="edit sm" onclick="openProfileModal()">👤 Profilim & Özet</button>
      <button class="del sm" onclick="goHome()">🏠 İlk Girişe Dön</button>
    </div>
  </div>

  <div id="coach_note_banner" class="coach-banner hidden">
    <span style="font-size:22px">📌</span>
    <div>
      <b style="color:#f59e0b">Yönetici / Antrenör Notu:</b>
      <span id="coach_note_text" style="margin-left:6px"></span>
    </div>
  </div>

  <div class="top-journey">
    <div class="streak-box">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap">
        <b style="font-size:15px">🔥 1 Haftalık Seri Geçmişi <span id="streak_count" style="color:#f97316;font-size:13px">(0/7)</span></b>
        <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">
          <span id="timer_24h" class="timer-pill">⏳ 24s 00dk</span>
          <button class="sec sm" style="padding:4px 10px;font-size:12px;border:1px solid #f97316" onclick="openFlameHistoryModal()">📜 Tüm Günler (<span id="total_flames_badge">0</span>)</button>
        </div>
      </div>
      <div id="streak_24h_note" style="font-size:11px;color:var(--text-muted);margin-top:3px">Her gün ayrı kaydedilir; kutulara basarak o günün besin ve kalorisine dönebilirsin.</div>
      <div class="streak-days" id="streak_days"></div>
      <div class="streak-pop hidden" id="streak_pop"></div>
    </div>

    <div class="evo-box">
      <div style="display:flex;justify-content:space-between;align-items:center">
        <b style="font-size:15px">🏆 3 Aylık Dönüşüm Serüveni</b>
        <span id="evo_badge" style="font-size:12px;font-weight:800;color:#10b981">1. Gün • Başlangıç</span>
      </div>
      <div style="font-size:11px;color:var(--text-muted);margin-top:2px">Tarih ilerledikçe formun ve motivasyonun adım adım zirveye taşınır</div>
      <div class="evo-stages" id="evo_stages"></div>
    </div>
  </div>

  <div class="dash-layout">
    <div>
      <div class="fancy-water">
        <div style="display:flex;justify-content:space-between;align-items:center">
          <b style="font-size:17px">💧 Günlük Su Takibi</b>
          <span id="w_pct_badge" style="background:#0284c7;color:#fff;padding:3px 9px;border-radius:8px;font-size:12px;font-weight:800">0%</span>
        </div>
        <div class="water-ring-wrap">
          <div class="water-orb">
            <div class="water-wave" id="w_wave" style="height:0%"></div>
            <span id="w_pct">0%</span>
          </div>
          <div>
            <div style="font-size:24px;font-weight:900;color:#38bdf8"><span id="w_cur">0</span> ml</div>
            <div style="font-size:13px;color:var(--text-sub);font-weight:600">Hedef: <b id="w_goal">2500</b> ml</div>
            <div style="font-size:12px;color:var(--text-muted);margin-top:2px" id="w_glasses">0.0 Bardak içildi</div>
          </div>
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px">
          <button class="wat sm" style="width:100%" onclick="addWater(200)">🥛 +1 Bardak (200ml)</button>
          <button class="wat sm" style="width:100%" onclick="addWater(500)">🧴 +1 Şişe (500ml)</button>
        </div>
        <button class="sec sm" style="width:100%;margin-top:7px" onclick="addWater(-200)">↩ 200 ml Geri Al</button>
      </div>

      <div class="fancy-weight">
        <div style="display:flex;justify-content:space-between;align-items:center">
          <b style="font-size:17px">⚖️ Güncel Kilo</b>
          <span class="w-badge" id="w_diff">Başlangıç</span>
        </div>
        <div class="w-hero">
          <div>
            <span style="font-size:12px;color:var(--text-muted);display:block;font-weight:700">SON TARTIM</span>
            <b id="cur_weight_big" style="font-size:28px;font-weight:900;color:#10b981">-- kg</b>
          </div>
          <div style="text-align:right">
            <span style="font-size:12px;color:var(--text-muted);display:block;font-weight:700">HEDEF</span>
            <b id="goal_label_short" style="font-size:14px;color:var(--text-main)">Kilo Koruma</b>
          </div>
        </div>
        <div style="display:flex;gap:7px">
          <input id="new_w" type="number" step="0.1" placeholder="Yeni kilo (Örn: 81.2)" style="margin:0">
          <button class="sm" style="white-space:nowrap;padding:0 14px" onclick="logWeight()">Güncelle</button>
        </div>
        <div class="wlist" id="weight_hist"></div>
      </div>
    </div>

    <div>
      <div class="sgrid">
        <div class="sbox"><span>GÜNLÜK HEDEF</span><b id="rc">0 kcal</b></div>
        <div class="sbox" style="border-color:#3b82f6"><span>ALINAN KALORİ</span><b id="rtaken" style="color:#3b82f6">0 kcal</b></div>
        <div class="sbox" style="border-color:#10b981"><span>KALAN KALORİ</span><b id="rrem" style="color:#10b981">0 kcal</b></div>
      </div>

      <div class="macros">
        <div class="m" style="border-bottom:4px solid #3b82f6">
          <div class="mtitle" style="color:#3b82f6">PROTEİN</div>
          <div class="mval" id="mp">0g</div>
          <div class="msub" id="mp_t">Hedef: 0g</div>
        </div>
        <div class="m" style="border-bottom:4px solid #f97316">
          <div class="mtitle" style="color:#f97316">KARBONHİDRAT</div>
          <div class="mval" id="mc">0g</div>
          <div class="msub" id="mc_t">Hedef: 0g</div>
        </div>
        <div class="m" style="border-bottom:4px solid #eab308">
          <div class="mtitle" style="color:#eab308">YAĞ</div>
          <div class="mval" id="mf">0g</div>
          <div class="msub" id="mf_t">Hedef: 0g</div>
        </div>
        <div class="m" style="border-bottom:4px solid #ef4444">
          <div class="mtitle" style="color:#ef4444">ŞEKER</div>
          <div class="mval" id="ms">0g</div>
          <div class="msub" id="ms_t">Limit: &lt;0g</div>
        </div>
      </div>

      <div class="panel">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:8px">
          <b style="font-size:17px">🍽️ Yediğin Besini ve Ölçüsünü Seç <span id="active_date_lbl" style="color:#10b981;font-size:14px"></span></b>
          <div style="display:flex;gap:8px;flex-wrap:wrap">
            <button class="adm-btn sm" onclick="openBarcodeModal()">📷 Barkod Okut</button>
            <button class="edit sm" onclick="toggleOnlinePanel()">🔍 İnternetten Marka/Besin Bul veya Kendin Ekle</button>
          </div>
        </div>

        <div id="quick_foods_bar" class="quick-bar hidden"></div>

        <div id="nfb" class="hidden" style="background:var(--sub-bg);padding:14px;border-radius:12px;margin-bottom:14px;border:1px solid #3b82f6">
          <div style="font-size:14px;color:#3b82f6;font-weight:700;margin-bottom:8px">1. Marka veya Besin Ara (Büyük/Küçük Harf Farketmez, Yazınca Anında Çıkar):</div>
          <div style="display:flex;gap:8px">
            <input id="oq" placeholder="Örn: eti, ülker, pınar, torku, içim, sütaş, pirinç patlağı..." oninput="onOnlineInput()" onkeydown="if(event.key==='Enter')searchOnline(true)" style="margin:0">
            <button class="edit sm" style="white-space:nowrap;padding:0 16px;font-size:14px" onclick="searchOnline(true)">İnternette Ara</button>
          </div>
          <div id="ores" style="max-height:220px;overflow-y:auto;margin-top:6px"></div>

          <div style="border-top:1px solid var(--panel-border);margin:12px 0 8px;padding-top:10px;font-size:14px;color:#10b981;font-weight:700">2. Veya 100g Değerlerini Kendin Yazarak Ekle:</div>
          <div class="row"><input id="nfn" placeholder="Besin / Marka Adı"><input id="nfc" type="number" placeholder="100g Kalorisi (kcal)"></div>
          <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px"><input id="nfp" type="number" placeholder="Protein (g)"><input id="nfcb" type="number" placeholder="Karb (g)"><input id="nff" type="number" placeholder="Yağ (g)"><input id="nfs" type="number" placeholder="Şeker (g)"></div>
          <button onclick="addFood()">Listeye Kaydet</button>
        </div>

        <input id="fsearch" placeholder="🔎 Yüklü besinler ve markalar içinde ara (örn: eti, ülker, pınar, tavuk, ekmek)..." oninput="filterFoods()" style="margin-bottom:8px;border-color:#10b981">
        <div class="row4">
          <div><label style="font-size:13px;color:var(--text-sub);font-weight:600">Besin Seç</label><select id="sf" onchange="prev()"></select></div>
          <div><label style="font-size:13px;color:var(--text-sub);font-weight:600">Miktar / Adet</label><input id="ig" type="number" value="100" min="0.1" step="any" oninput="prev()" style="font-weight:700;font-size:16px"></div>
          <div>
            <label style="font-size:13px;color:var(--text-sub);font-weight:600">Ölçü Birimi</label>
            <select id="sunit" onchange="onUnitChange()">
              <option value="1" data-label="Gram">Gram (g)</option>
              <option value="200" data-label="Su Bardağı">1 Su Bardağı (200g)</option>
              <option value="100" data-label="Çay Bardağı">1 Çay Bardağı (100g)</option>
              <option value="15" data-label="Yemek Kaşığı">1 Yemek Kaşığı (15g)</option>
              <option value="7" data-label="Tatlı Kaşığı">1 Tatlı Kaşığı (7g)</option>
              <option value="200" data-label="Kepçe">1 Kepçe (200g)</option>
              <option value="250" data-label="Kase / Porsiyon">1 Kase / Tabak (250g)</option>
              <option value="30" data-label="Dilim">1 Dilim (30g)</option>
              <option value="60" data-label="Çeyrek Ekmek">Çeyrek Ekmek (60g)</option>
              <option value="125" data-label="Yarım Ekmek">Yarım Ekmek (125g)</option>
              <option value="60" data-label="Adet (Orta Boy)">1 Adet / Yumurta (60g)</option>
              <option value="100" data-label="Avuç İçi">1 Avuç İçi (100g)</option>
            </select>
          </div>
          <div><label style="font-size:13px;color:var(--text-sub);font-weight:600">Öğün Seç</label><select id="sm_meal"><option>Kahvaltı</option><option>Öğle Yemeği</option><option>Akşam Yemeği</option><option>Aperatif / Diğer</option></select></div>
        </div>

        <div class="prev-box" id="pbar"></div>
        <button onclick="addLog()" style="font-size:17px;padding:15px">➕ Besini Listeye Ekle</button>
      </div>

      <div class="mgrid" id="mgrid"></div>

      <div style="margin-top:14px">
        <button onclick="saveDayExplicit()" style="background:linear-gradient(135deg,#059669,#10b981);color:#fff;font-size:17px;padding:15px;box-shadow:0 8px 20px rgba(16,185,129,0.3)">
          💾 Bu Günün Besinlerini Kaydet
        </button>
        <div id="save_banner" class="save-banner hidden">
          <span id="save_banner_txt">✅ Kaydedildi</span>
          <span style="font-size:12px;color:var(--text-sub)">Her gün ayrı kaydedilir; geri dönünce bu gün açılır.</span>
        </div>
      </div>
    </div>
  </div>

  <div style="font-size:13px;color:var(--text-muted);text-align:center;margin-top:14px">⚠️ Bu uygulama tıbbi tavsiye değildir. (Bazal Metabolizma Hızı: <b id="rb" style="color:var(--text-main)">0</b> kcal)</div>
</div>

<!-- 4. YÖNETİCİ PANELİ -->
<div class="card wide hidden" id="s4">
  <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;border-bottom:1px solid var(--panel-border);padding-bottom:14px">
    <div>
      <div style="display:flex;align-items:center;gap:10px">
        <img class="app-logo logo-adm" alt="DiyetLover">
        <span style="background:#f59e0b;color:#0f172a;padding:3px 9px;border-radius:7px;font-size:12px;font-weight:900">🛡️ YÖNETİCİ KONTROL MERKEZİ</span>
        <span id="adm_date_badge" style="color:#10b981;font-weight:800;font-size:14px"></span>
      </div>
      <h1 style="text-align:left;font-size:25px;margin-top:4px">Öğrenci Form & Kalori Takip Sistemi</h1>
      <div class="sub" style="text-align:left;margin:2px 0 0">Tüm öğrencilerinizin güncel kilosunu, günlük aldığı kaloriyi ve öğün detaylarını canlı izleyin</div>
    </div>

    <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
      <div class="date-pill">
        <button class="sec sm" style="padding:5px 9px;font-size:12px" onclick="admShiftDay(-1)">◀ Önceki Gün</button>
        <div class="date-trigger" onclick="openAdmDatePicker()">
          <span style="font-size:13px">📅</span>
          <input type="date" id="adm_date" onchange="loadAdminDashboard()" onclick="event.stopPropagation()">
        </div>
        <button class="sm" style="padding:5px 9px;font-size:12px" onclick="admShiftDay(1)">Sonraki Gün ▶</button>
      </div>
      <button class="sec sm" onclick="exportAdminReport()">📥 Excel Raporu İndir</button>
      <button class="sec sm" onclick="downloadBackup()">💾 Tüm Verileri Yedekle</button>
      <button class="edit sm" onclick="loadAdminDashboard()">🔄 Yenile</button>
      <button class="theme-btn" onclick="toggleTheme()">☀️ Aydınlık Tema</button>
      <button class="del sm" onclick="goHome()">🚪 Çıkış Yap</button>
    </div>
  </div>

  <div class="adm-kpi-grid" id="adm_kpis"></div>

  <div style="display:flex;gap:10px;margin:12px 0;flex-wrap:wrap;align-items:center">
    <input id="adm_search" placeholder="🔎 Öğrenci adı veya branşa göre filtrele (Örn: Yusuf, Fitness)..." oninput="renderAdminTable()" style="margin:0;flex:1;min-width:240px;border-color:#f59e0b">
    <select id="adm_filter_status" onchange="renderAdminTable()" style="margin:0;width:auto;min-width:200px">
      <option value="all">Tüm Öğrenciler</option>
      <option value="active">Bugün Besin Girenler</option>
      <option value="target_ok">Hedef Kaloriyi Tutturanlar</option>
      <option value="empty">Henüz Giriş Yapmayanlar</option>
    </select>
  </div>

  <div class="table-wrap">
    <table class="adm-tbl">
      <thead>
        <tr>
          <th>Öğrenci</th>
          <th>Branş & Hedef</th>
          <th>Güncel Kilo & Değişim</th>
          <th>Alınan / Hedef Kalori</th>
          <th>Makrolar (P / K / Y)</th>
          <th>Su Tüketimi</th>
          <th>Durum</th>
          <th>İşlem</th>
        </tr>
      </thead>
      <tbody id="adm_tbody"></tbody>
    </table>
  </div>
</div>

<!-- SAĞ ALT YAPAY ZEKA AMBLEMİ & SOHBET KUTUSU -->
<button id="ai_fab" class="hidden" title="DiyetLover Yapay Zeka Asistanı" onclick="toggleAiChat()">
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    <path d="M12 2l2.4 6.6L21 11l-6.6 2.4L12 20l-2.4-6.6L3 11l6.6-2.4L12 2z"/>
    <path d="M19 3l.8 2.2L22 6l-2.2.8L19 9l-.8-2.2L16 6l2.2-.8L19 3z"/>
  </svg>
</button>

<div id="ai_chat_box" class="hidden">
  <div class="ai-head">
    <b>✨ DiyetLover AI Asistan</b>
    <button class="ai-close" onclick="toggleAiChat()">✕</button>
  </div>
  <div class="ai-msgs" id="ai_msgs">
    <div class="ai-msg bot">Merhaba! Bugünkü kalori, makro, su ve kilo verilerine göre sana özel öneriler verebilirim. Ne sormak istersin?</div>
  </div>
  <div class="ai-quick">
    <button type="button" class="ai-qbtn" onclick="askAiQuick('Kalan kalorime göre akşam ne yiyeyim?')">🍽️ Akşam önerisi</button>
    <button type="button" class="ai-qbtn" onclick="askAiQuick('Bugünkü protein ve makro dengem nasıl?')">💪 Makro analizi</button>
    <button type="button" class="ai-qbtn" onclick="askAiQuick('Su tüketimim yeterli mi?')">💧 Su durumu</button>
  </div>
  <div class="ai-input-row">
    <input id="ai_inp" placeholder="Sorunu yaz..." onkeydown="if(event.key==='Enter')sendAiMsg()">
    <button type="button" onclick="sendAiMsg()">Gönder</button>
  </div>
</div>

<!-- YÖNETİCİ: ÖĞRENCİ DETAY İNCELEME & NOT MODALI -->
<div class="modal-backdrop hidden" id="adm_student_modal" onclick="if(event.target===this)closeAdminStudentModal()">
  <div class="modal-card" style="max-width:740px">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--panel-border);padding-bottom:10px">
      <b style="font-size:20px" id="adm_st_title">📋 Öğrenci Form & Beslenme Detayı</b>
      <button class="del sm" onclick="closeAdminStudentModal()">✕ Kapat</button>
    </div>
    <div id="adm_st_body" style="margin-top:12px"></div>
    <button class="sec" style="margin-top:14px" onclick="closeAdminStudentModal()">Kapat</button>
  </div>
</div>

<!-- PROFİL & ÖZET MODALI -->
<div class="modal-backdrop hidden" id="prof_modal" onclick="if(event.target===this)closeProfileModal()">
  <div class="modal-card">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--panel-border);padding-bottom:10px">
      <b style="font-size:20px">👤 Genel Profil & Özet Bilgiler</b>
      <button class="del sm" onclick="closeProfileModal()">✕ Kapat</button>
    </div>
    <div id="prof_modal_body" style="margin-top:12px"></div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:16px">
      <button class="edit" onclick="closeProfileModal();openProfileEdit()">✏️ Ölçüleri & Hedefi Düzenle</button>
      <button class="sec" onclick="closeProfileModal()">Tamam</button>
    </div>
  </div>
</div>

<!-- TÜM GÜNLER / SERİ GEÇMİŞİ DETAY MODALI -->
<div class="modal-backdrop hidden" id="flame_modal" onclick="if(event.target===this)closeFlameHistoryModal()">
  <div class="modal-card">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--panel-border);padding-bottom:10px">
      <b style="font-size:20px">📜 Seri Geçmişi & Kayıtlı Tüm Günler</b>
      <button class="del sm" onclick="closeFlameHistoryModal()">✕ Kapat</button>
    </div>
    <div style="font-size:13px;color:var(--text-sub);margin:10px 0">
      Geçmiş günlerin silinmez; istediğin tarihe tıklayarak o gün girdiğin besinleri ve aldığın kaloriyi doğrudan ekranda açabilirsin.
    </div>
    <div id="flame_modal_body" style="margin-top:10px;max-height:400px;overflow-y:auto"></div>
    <button class="sec" style="margin-top:14px" onclick="closeFlameHistoryModal()">Kapat</button>
  </div>
</div>

<!-- HAFTALIK & AYLIK RAPOR / ANALİZ MODALI -->
<div class="modal-backdrop hidden" id="report_modal" onclick="if(event.target===this)closeWeeklyReportModal()">
  <div class="modal-card">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--panel-border);padding-bottom:10px">
      <b style="font-size:20px">📊 Haftalık & Aylık Beslenme Raporu</b>
      <button class="del sm" onclick="closeWeeklyReportModal()">✕ Kapat</button>
    </div>
    <div class="tabs" style="margin-top:12px">
      <div id="rep_t1" class="tab active" onclick="renderReportTab('week')">Son 7 Gün (Haftalık)</div>
      <div id="rep_t2" class="tab" onclick="renderReportTab('month')">Son 30 Gün (Aylık)</div>
    </div>
    <div id="report_modal_body" style="margin-top:10px"></div>
    <button class="sec" style="margin-top:14px" onclick="closeWeeklyReportModal()">Kapat</button>
  </div>
</div>

<!-- MOBİL UYUMLU BARKOD OKUMA & OTOMATİK KAYDETME MODALI -->
<div class="modal-backdrop hidden" id="barcode_modal" onclick="if(event.target===this)closeBarcodeModal()">
  <div class="modal-card" style="max-width:460px;padding:18px">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--panel-border);padding-bottom:10px">
      <b style="font-size:18px">📷 Barkod Tara & Otomatik Kaydet</b>
      <button class="del sm" onclick="closeBarcodeModal()">✕ Kapat</button>
    </div>

    <div id="barcode_reader" style="width:100%;margin-top:12px;border-radius:14px;overflow:hidden;background:#000;min-height:220px"></div>
    <div id="barcode_status" style="margin-top:10px;font-size:13px;font-weight:700;text-align:center;color:var(--text-sub)">
      Kamerayı ürün barkoduna tut...
    </div>

    <div class="barcode-manual-row">
      <input id="barcode_manual" type="tel" inputmode="numeric" placeholder="Barkod numarasını elle gir..." onkeydown="if(event.key==='Enter')submitManualBarcode()">
      <button type="button" onclick="submitManualBarcode()">Bul & Kaydet</button>
    </div>

    <div id="barcode_not_found" class="hidden" style="margin-top:12px;padding:12px;border-radius:12px;border:1px solid #f59e0b;background:rgba(245,158,11,0.12)">
      <div style="font-size:13px;font-weight:800;color:#f59e0b;margin-bottom:6px">
        Ürün internette bulunamadı. 1 kere kaydet, sonraki okutmalarda direkt gelsin:
      </div>
      <input id="bm_name" placeholder="Ürün / Marka Adı" style="margin:4px 0">
      <div class="row">
        <input id="bm_cal" type="number" step="any" placeholder="100g Kalori (kcal)" style="margin:4px 0">
        <input id="bm_p" type="number" step="any" placeholder="Protein (g)" style="margin:4px 0">
      </div>
      <div class="row">
        <input id="bm_c" type="number" step="any" placeholder="Karb (g)" style="margin:4px 0">
        <input id="bm_f" type="number" step="any" placeholder="Yağ (g)" style="margin:4px 0">
      </div>
      <button style="margin-top:8px" onclick="saveManualBarcodeFood()">💾 Bu Barkodla Kaydet ve Seç</button>
    </div>
  </div>
</div>

<script>
const LOGO_ICON='data:image/webp;base64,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';
document.querySelectorAll('img.app-logo').forEach(i=>{ i.src = LOGO_ICON; });
document.getElementById('fav').href = LOGO_ICON;

let splashTimer=null;
function showSplash(ms){
  return new Promise(resolve=>{
    clearTimeout(splashTimer);
    const bar = splash.querySelector('.splash-bar i');
    const im = splash.querySelector('img');
    bar.style.animation = 'none'; void bar.offsetWidth;
    bar.style.animation = `splashFill ${ms}ms linear forwards`;
    im.style.animation = 'none'; void im.offsetWidth;
    im.style.animation = '';
    splash.classList.remove('out');
    splashTimer = setTimeout(resolve, ms);
  });
}
function hideSplash(){ splash.classList.add('out'); }

function finishSplash() {
  var sp = document.getElementById('splash');
  var login = document.getElementById('s1');
  if (sp) {
    sp.classList.add('out');
    setTimeout(function() { sp.style.display = 'none'; }, 500);
  }
  if (login) {
    login.classList.remove('hidden');
  }
}
window.addEventListener('DOMContentLoaded', function() {
  setTimeout(finishSplash, 2000);
});
setTimeout(finishSplash, 2500);

const imgs=[
  'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?auto=format&fit=crop&w=1600&q=80',
  'https://images.unsplash.com/photo-1517836357463-d25dfeac3438?auto=format&fit=crop&w=1600&q=80',
  'https://images.unsplash.com/photo-1490645935967-10de6ba17061?auto=format&fit=crop&w=1600&q=80',
  'https://images.unsplash.com/photo-1534438327276-14e5300c3a48?auto=format&fit=crop&w=1600&q=80'
];
let idx=0,mode='login',uid=1,uname='',prof=null,allFoods=[],filteredFoods=[],myLogs=[],onlineItems=[],searchTimer=null,activeSearchToken=0,waterMl=0,streakDays=[],flameHistory=[],frequentFoods=[],weightList=[],journeyDay=1,currentActiveDate='',startDate='',streak24State={active:true,expired:false,remaining_sec:86400,streak_count:1};
let adminToken='', adminStudents=[];
let html5Qr = null, lastScannedCode = '', barcodeBusy = false;

setInterval(()=>{
  idx=(idx+1)%imgs.length;
  document.getElementById('bg').style.backgroundImage=`url('${imgs[idx]}')`;
},5000);

setInterval(()=>{
  if(!uid || s3.classList.contains('hidden')) return;
  if(streak24State && streak24State.remaining_sec > 0){
    streak24State.remaining_sec -= 1;
    update24hBadge();
  } else if(streak24State && !streak24State.expired){
    streak24State.expired = true;
    streak24State.active = false;
    update24hBadge();
  }
}, 1000);

function update24hBadge(){
  const el = document.getElementById('timer_24h');
  const noteEl = document.getElementById('streak_24h_note');
  if(!el) return;
  if(streak24State.expired || streak24State.remaining_sec <= 0){
    el.classList.add('expired');
    el.innerText = '💔 24s Doldu • Seri Sona Erdi';
    if(noteEl) noteEl.innerText = '24 saat içinde giriş yapılmadığı için önceki seri sona erdi; besin girerek yeni serini başlat!';
  } else {
    el.classList.remove('expired');
    const sec = streak24State.remaining_sec;
    const h = Math.floor(sec / 3600);
    const m = Math.floor((sec % 3600) / 60);
    const s = sec % 60;
    el.innerText = `⏳ Seri Koruması: ${String(h).padStart(2,'0')}s ${String(m).padStart(2,'0')}dk ${String(s).padStart(2,'0')}sn`;
    if(noteEl) noteEl.innerText = 'Her gün ayrı kaydedilir; 24 saat içinde giriş yaptığın sürece serin devam eder.';
  }
}

const api=async(u,d)=>(await fetch(u,{method:'POST',body:JSON.stringify(d)})).json();

function todayStr(){
  const d = new Date();
  const off = d.getTimezoneOffset();
  return new Date(d.getTime() - off*60000).toISOString().slice(0,10);
}

function formatTrDate(iso){
  if(!iso || iso.length < 10) return iso;
  return `${iso.slice(8,10)}.${iso.slice(5,7)}.${iso.slice(0,4)}`;
}

function normTr(s){
  if(!s) return '';
  return s.replace(/İ/g,'i').replace(/I/g,'i').replace(/ı/g,'i')
          .replace(/Ş/g,'s').replace(/ş/g,'s')
          .replace(/Ğ/g,'g').replace(/ğ/g,'g')
          .replace(/Ü/g,'u').replace(/ü/g,'u')
          .replace(/Ö/g,'o').replace(/ö/g,'o')
          .replace(/Ç/g,'c').replace(/ç/g,'c')
          .toLowerCase().trim();
}

function applyTheme(t){
  document.body.classList.toggle('light', t==='light');
  document.querySelectorAll('.theme-btn').forEach(b=>{
    b.innerText = t==='light' ? '🌙 Karanlık Tema' : '☀️ Aydınlık Tema';
  });
}
function toggleTheme(){
  const next = document.body.classList.contains('light') ? 'dark' : 'light';
  localStorage.setItem('dl_theme', next);
  applyTheme(next);
}
applyTheme(localStorage.getItem('dl_theme') || 'dark');

function sm(m){
  mode = m;
  t1.classList.toggle('active', m === 'login');
  t2.classList.toggle('active', m === 'reg');
  t3.classList.toggle('active', m === 'admin');
  e1.innerText = '';

  if(m === 'admin'){
    user_auth_form.classList.add('hidden');
    admin_auth_form.classList.remove('hidden');
    login_sub.innerText = 'Yönetici & Antrenör Kontrol Girişi';
    setTimeout(()=>adm_pass.focus(), 50);
  } else {
    admin_auth_form.classList.add('hidden');
    user_auth_form.classList.remove('hidden');
    login_sub.innerText = 'Öğrenci & Yönetici Form Takip Platformu';
    ab.innerText = m === 'login' ? 'Öğrenci Girişi Yap →' : 'Kayıt Ol ve Başla →';
  }
}

function goHome(){
  uid = 0; uname = ''; prof = null; myLogs = []; currentActiveDate = ''; startDate = ''; adminToken = '';
  u.value = ''; p.value = ''; adm_pass.value = ''; e1.innerText = ''; e2.innerText = '';
  s2.classList.add('hidden');
  s3.classList.add('hidden');
  s4.classList.add('hidden');
  ai_fab.classList.add('hidden');
  ai_chat_box.classList.add('hidden');
  prof_modal.classList.add('hidden');
  flame_modal.classList.add('hidden');
  report_modal.classList.add('hidden');
  adm_student_modal.classList.add('hidden');
  closeBarcodeModal();
  save_banner.classList.add('hidden');
  coach_note_banner.classList.add('hidden');
  sm('login');
  s1.classList.remove('hidden');
}

function goHomeForUser(username){
  const target = username;
  goHome();
  u.value = target;
  e1.style.color = '#10b981';
  e1.innerText = 'Hesabın oluşturuldu! Şimdi şifreni girip giriş yapabilirsin.';
  setTimeout(()=>{ e1.style.color = '#ef4444'; }, 5000);
}

window.addEventListener('DOMContentLoaded', () => {
  setTimeout(() => { u.value = ''; p.value = ''; }, 60);
});

async function auth(){
  e1.innerText='';
  if(!u.value.trim() || !p.value.trim()){
    e1.innerText='Lütfen kullanıcı adı ve şifre girin.';
    return;
  }
  const enteredName = u.value.trim();
  const r=await api(mode==='login'?'/api/login':'/api/register',{u:enteredName,p:p.value});
  if(r.err){ e1.innerText=r.err; return; }
  if(mode==='reg'){
    uid=r.uid; uname=enteredName;
    s1.classList.add('hidden');
    back_dash_btn_toggle(false);
    wt.innerText='Hoş Geldin, '+uname;
    s2.classList.remove('hidden');
    return;
  }
  const wait = showSplash(1500);
  uid=r.uid; uname=r.u || enteredName; prof=r.profile;
  s1.classList.add('hidden');
  if(!prof){
    await wait; hideSplash();
    back_dash_btn_toggle(false);
    wt.innerText='Hoş Geldin, '+uname;
    s2.classList.remove('hidden');
  } else {
    currentActiveDate = localStorage.getItem('dl_last_date_' + uid) || todayStr();
    sel_date.value = currentActiveDate;
    await initDash();
    await wait; hideSplash();
  }
}

async function adminLogin(){
  e1.innerText = '';
  const pw = adm_pass.value.trim();
  if(!pw){ e1.innerText = 'Lütfen yönetici şifresini girin.'; return; }
  const r = await api('/api/admin_login', { pass: pw });
  if(r.err){ e1.innerText = r.err; return; }
  const wait = showSplash(1500);
  adminToken = r.token;
  s1.classList.add('hidden');
  s4.classList.remove('hidden');
  adm_date.value = todayStr();
  await loadAdminDashboard();
  await wait; hideSplash();
}

function openAdmDatePicker(){
  if(adm_date.showPicker){ adm_date.showPicker(); } else { adm_date.focus(); adm_date.click(); }
}

function admShiftDay(delta){
  const cur = adm_date.value || todayStr();
  const d = new Date(cur + 'T12:00:00');
  d.setDate(d.getDate() + delta);
  adm_date.value = d.toISOString().slice(0,10);
  loadAdminDashboard();
}

async function loadAdminDashboard(){
  if(!adminToken) return;
  const dt = adm_date.value || todayStr();
  adm_date_badge.innerText = `📅 ${formatTrDate(dt)}`;
  const r = await api('/api/admin_overview', { token: adminToken, date: dt });
  if(r.err){ alert(r.err); return; }
  adminStudents = r.students || [];

  const totalSt = adminStudents.length;
  const activeSt = adminStudents.filter(s => s.cal_taken > 0).length;
  const okSt = adminStudents.filter(s => s.flame_ok).length;
  const avgCal = activeSt ? Math.round(adminStudents.filter(s=>s.cal_taken>0).reduce((a,b)=>a+b.cal_taken,0)/activeSt) : 0;

  adm_kpis.innerHTML = `
    <div class="adm-kpi" style="border-bottom:4px solid #f59e0b"><span>TOPLAM ÖĞRENCİ</span><b style="color:#f59e0b">${totalSt}</b></div>
    <div class="adm-kpi" style="border-bottom:4px solid #3b82f6"><span>BUGÜN BESİN GİREN</span><b style="color:#3b82f6">${activeSt} / ${totalSt}</b></div>
    <div class="adm-kpi" style="border-bottom:4px solid #10b981"><span>HEDEFİ TUTTURAN</span><b style="color:#10b981">${okSt} Öğrenci</b></div>
    <div class="adm-kpi" style="border-bottom:4px solid #38bdf8"><span>ORTALAMA KALORİ</span><b style="color:#38bdf8">${avgCal} kcal</b></div>
  `;
  renderAdminTable();
}

function renderAdminTable(){
  const q = normTr(adm_search.value);
  const f = adm_filter_status.value;
  const rows = adminStudents.filter(s => {
    const matchText = !q || normTr(s.username).includes(q) || normTr(s.program).includes(q);
    if(!matchText) return false;
    if(f === 'active') return s.cal_taken > 0;
    if(f === 'target_ok') return s.flame_ok;
    if(f === 'empty') return s.cal_taken === 0;
    return true;
  });

  if(!rows.length){
    adm_tbody.innerHTML = `<tr><td colspan="8" style="text-align:center;color:var(--text-muted);padding:22px">Bu filtreye uygun öğrenci bulunamadı.</td></tr>`;
    return;
  }

  adm_tbody.innerHTML = rows.map(s => {
    const gTxt = s.goal==='lose'?'Kilo Verme':(s.goal==='gain'?'Kilo Alma':'Kilo Koruma');
    const diff = +(s.cur_weight - s.start_weight).toFixed(1);
    const diffTxt = diff === 0 ? 'Değişim yok' : (diff > 0 ? `+${diff} kg` : `${diff} kg`);
    const diffClr = diff === 0 ? 'var(--text-muted)' : (diff < 0 ? '#10b981' : '#f97316');

    const pct = s.cal_target > 0 ? Math.min(100, Math.round((s.cal_taken / s.cal_target) * 100)) : 0;
    let statusBadge = `<span class="pill-status pill-empty">Henüz Giriş Yok</span>`;
    if(s.cal_taken > 0){
      if(s.flame_ok) statusBadge = `<span class="pill-status pill-ok">🔥 Hedefte (%${pct})</span>`;
      else if(s.cal_taken > s.cal_target + 250) statusBadge = `<span class="pill-status pill-over">⚠️ Hedef Aşıldı</span>`;
      else statusBadge = `<span class="pill-status pill-low">Devam Ediyor (%${pct})</span>`;
    }

    const streakTag = s.streak_expired
      ? `<div style="font-size:11px;color:#ef4444;font-weight:700">💔 Seri Sona Erdi (24s)</div>`
      : `<div style="font-size:11px;color:#f97316;font-weight:700">🔥 ${s.streak_count || 1}. Gün Seri</div>`;

    return `
      <tr>
        <td>
          <div style="font-weight:900;font-size:15px">${s.username}</div>
          <div style="font-size:11px;color:var(--text-muted)">Kayıt: ${formatTrDate(s.start_date)} • ${s.meal_count} Öğün</div>
          ${streakTag}
        </td>
        <td>
          <div style="font-weight:700">${s.program}</div>
          <div style="font-size:12px;color:var(--text-sub)">${gTxt}</div>
        </td>
        <td>
          <b style="font-size:16px;color:#10b981">${s.cur_weight} kg</b>
          <div style="font-size:11px;color:${diffClr};font-weight:700">Başlangıç: ${s.start_weight} kg (${diffTxt})</div>
        </td>
        <td>
          <div style="font-weight:900;font-size:15px;color:#3b82f6">${Math.round(s.cal_taken)} <span style="font-size:12px;color:var(--text-muted)">/ ${Math.round(s.cal_target)} kcal</span></div>
          <div style="width:120px;height:6px;background:var(--sub-bg);border-radius:5px;overflow:hidden;margin-top:4px">
            <div style="width:${pct}%;height:100%;background:${s.cal_taken > s.cal_target+250 ? '#ef4444' : '#10b981'}"></div>
          </div>
        </td>
        <td style="font-size:13px;white-space:nowrap">
          <span style="color:#3b82f6;font-weight:800">P: ${s.p}g</span> •
          <span style="color:#f97316;font-weight:800">K: ${s.c}g</span> •
          <span style="color:#eab308;font-weight:800">Y: ${s.f}g</span>
        </td>
        <td>
          <b style="color:#38bdf8">${s.water_ml} ml</b>
          <div style="font-size:11px;color:var(--text-muted)">Hedef: ${s.water_goal} ml</div>
        </td>
        <td>${statusBadge}</td>
        <td>
          <div style="display:flex;gap:5px">
            <button class="adm-btn sm" onclick="inspectStudent(${s.id})">📋 Detay & Not</button>
            <button class="del sm" title="Öğrenciyi Sil" onclick="deleteStudent(${s.id},'${s.username.replace(/'/g,"\\'")}')">🗑️</button>
          </div>
        </td>
      </tr>`;
  }).join('');
}

async function deleteStudent(stUid, stName){
  if(!confirm(`"${stName}" adlı öğrenciyi ve tüm verilerini kalıcı olarak silmek istediğine emin misin?`)) return;
  const r = await api('/api/admin_delete_user', { token: adminToken, uid: stUid });
  if(r.err){ alert(r.err); return; }
  await loadAdminDashboard();
}

async function inspectStudent(stUid){
  const dt = adm_date.value || todayStr();
  const r = await api('/api/admin_student_detail', { token: adminToken, uid: stUid, date: dt });
  if(r.err){ alert(r.err); return; }
  const s = r.student;
  adm_st_title.innerText = `📋 ${s.username} — ${formatTrDate(dt)} Detayı`;

  const mealsHtml = (r.meals && r.meals.length)
    ? r.meals.map(m => `
        <div class="mitem">
          <div><b>[${m.meal}] ${m.name}</b> <span style="color:var(--text-muted);font-size:12px">(${m.unit_txt})</span></div>
          <div><b style="color:#10b981">${Math.round(m.cal)} kcal</b> <span style="font-size:12px;color:var(--text-sub)">P:${Math.round(m.p)} K:${Math.round(m.c)} Y:${Math.round(m.f)}</span></div>
        </div>`).join('')
    : `<div style="color:var(--text-muted);text-align:center;padding:12px">Bu tarihte henüz besin girişi yapılmamış.</div>`;

  const weightsHtml = (r.weights && r.weights.length)
    ? r.weights.slice(0,8).map(w => `<div class="wrow"><span>📅 ${formatTrDate(w.dt)}</span><b style="color:#10b981">${w.w} kg</b></div>`).join('')
    : `<div style="color:var(--text-muted);font-size:13px">Kilo kaydı yok.</div>`;

  adm_st_body.innerHTML = `
    <div class="pstat-grid">
      <div class="pstat"><span>GÜNCEL KİLO</span><b style="color:#10b981">${s.cur_weight} kg</b></div>
      <div class="pstat"><span>ALINAN / HEDEF</span><b style="color:#3b82f6">${Math.round(r.cal_taken)} / ${Math.round(s.cal_target)}</b></div>
      <div class="pstat"><span>SU TÜKETİMİ</span><b style="color:#38bdf8">${r.water_ml} ml</b></div>
    </div>
    <div style="background:rgba(245,158,11,0.12);border:1px solid #f59e0b;border-radius:12px;padding:12px;margin:10px 0">
      <b style="color:#f59e0b;font-size:13px">📌 Öğrenciye Koç Notu Bırak (Öğrenci panelinde görünür):</b>
      <textarea id="coach_note_inp" rows="2" placeholder="Örn: Bu hafta su tüketimini biraz artır, proteinin harika gidiyor!" style="margin:6px 0 8px">${r.coach_note || ''}</textarea>
      <button class="adm-btn sm" onclick="saveCoachNote(${s.id})">💾 Notu Kaydet</button>
    </div>
    <h3 style="margin:12px 0 6px;font-size:15px">🍽️ ${formatTrDate(dt)} Tarihinde Yediği Besinler</h3>
    <div style="background:var(--panel-bg);border:1px solid var(--panel-border);border-radius:12px;padding:8px 12px">${mealsHtml}</div>
    <h3 style="margin:14px 0 6px;font-size:15px">⚖️ Son Kilo Geçmişi</h3>
    <div style="background:var(--panel-bg);border:1px solid var(--panel-border);border-radius:12px;padding:8px 12px">${weightsHtml}</div>
  `;
  adm_student_modal.classList.remove('hidden');
}

async function saveCoachNote(stUid){
  const note = coach_note_inp.value.trim();
  const r = await api('/api/admin_set_note', { token: adminToken, uid: stUid, note });
  if(r.ok){
    alert('Koç notu öğrenciye kaydedildi!');
  }
}

function closeAdminStudentModal(){ adm_student_modal.classList.add('hidden'); }

function downloadCsv(filename, rows){
  const csv = rows.map(r => r.map(v => `"${String(v ?? '').replace(/"/g,'""')}"`).join(';')).join('\n');
  const blob = new Blob(['\uFEFF' + csv], { type: 'text/csv;charset=utf-8;' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  a.click();
}

function exportAdminReport(){
  const dt = adm_date.value || todayStr();
  const header = ['Öğrenci','Branş','Hedef','Güncel Kilo (kg)','Başlangıç Kilo (kg)','Alınan Kalori','Hedef Kalori','Protein (g)','Karb (g)','Yağ (g)','Su (ml)','Seri Gün'];
  const rows = adminStudents.map(s => [
    s.username, s.program, s.goal, s.cur_weight, s.start_weight,
    Math.round(s.cal_taken), Math.round(s.cal_target), s.p, s.c, s.f, s.water_ml, s.streak_count
  ]);
  downloadCsv(`DiyetLover_Yonetici_Raporu_${dt}.csv`, [header, ...rows]);
}

function downloadBackup(){
  window.open('/api/admin_backup?token=' + encodeURIComponent(adminToken), '_blank');
}

async function exportStudentReport(){
  const r = await api('/api/weekly_report', { uid, mode: 'month' });
  const header = ['Tarih','Kalori (kcal)','Protein (g)','Karb (g)','Yağ (g)','Su (ml)','Öğün Sayısı'];
  const rows = (r.days || []).map(d => [d.dt, Math.round(d.cal), d.p, d.c, d.f, d.water_ml, d.meal_count]);
  downloadCsv(`DiyetLover_${uname}_Besin_Raporu.csv`, [header, ...rows]);
}

function back_dash_btn_toggle(show){
  document.getElementById('back-dash-btn').classList.toggle('hidden', !show);
}

function openProfileEdit(){
  w.value = prof.w; h.value = prof.h; a.value = prof.a;
  g.value = prof.g; act.value = prof.act; pr.value = prof.pr; gl.value = prof.gl;
  wt.innerText = 'Ölçü ve Hedeflerini Güncelle';
  back_dash_btn_toggle(true);
  s3.classList.add('hidden');
  s2.classList.remove('hidden');
}

async function save(){
  e2.innerText='';
  if(!w.value || !h.value || !a.value){
    e2.innerText='Lütfen kilo, boy ve yaş alanlarını doldurun.';
    return;
  }
  const r=await api('/api/prof',{uid,w:+w.value,h:+h.value,a:+a.value,g:g.value,act:+act.value,pr:pr.value,gl:gl.value});
  if(r.err){ e2.innerText=r.err; return; }
  const isFirstReg = !prof;
  prof=r.profile;
  s2.classList.add('hidden');
  if(isFirstReg){
    goHomeForUser(uname);
  } else {
    currentActiveDate = sel_date.value || todayStr();
    await initDash();
  }
}

async function initDash(){
  s3.classList.remove('hidden');
  ai_fab.classList.remove('hidden');
  const gTxt = prof.gl==='lose'?'Kilo Verme':(prof.gl==='gain'?'Kilo Alma':'Kilo Koruma');
  du.innerText = uname;
  u_avatar.innerText = (uname || 'U').slice(0,2);
  goal_label_short.innerText = gTxt;
  rc.innerText = prof.cal + ' kcal';
  rb.innerText = prof.bmr;
  w_goal.innerText = Math.round(prof.w * 35);
  dm_chips.innerHTML = `<span class="uchip sport">🏅 ${prof.pr}</span><span class="uchip goal">🎯 ${gTxt}</span><span class="uchip stage" id="chip_stage">✨ Başlangıç</span>`;
  await loadFoods();
  await loadLogs();
}

function getEvoStageInfo(dayNum){
  if(dayNum >= 90) return {idx:4, title:'90. Gün • Zirve Form'};
  if(dayNum >= 60) return {idx:3, title:'60. Gün • Atletik Form'};
  if(dayNum >= 30) return {idx:2, title:'30. Gün • Fit Başlangıç'};
  if(dayNum >= 14) return {idx:1, title:'14. Gün • Toparlanma'};
  return {idx:0, title:`${dayNum}. Gün • Başlangıç`};
}

function charSvg(stageIdx, gender){
  const isF = gender === 'female';
  const skin='#f1c27d', hair='#2c1810';
  const top=isF ? ['#ec4899','#f43f5e','#8b5cf6','#0ea5e9','#10b981'][stageIdx] : ['#64748b','#3b82f6','#0284c7','#059669','#f59e0b'][stageIdx];
  const bot=isF ? '#334155' : '#1e293b';
  const torsoW=[30,26,22,20,24][stageIdx];
  const waistW=[32,26,21,18,17][stageIdx];
  const shW=[26,28,31,34,39][stageIdx];
  const tx=30, shY=28, hipY=54;
  const cx=tx;
  const hairSvg = isF
    ? `<path d="M${cx-9},15 C${cx-12},2 ${cx+12},2 ${cx+9},15 L${cx+10},26 L${cx-10},26 Z" fill="${hair}"/>`
    : `<path d="M${cx-8},12 C${cx-8},4 ${cx+8},4 ${cx+8},12 Z" fill="${hair}"/>`;
  const smile=[
    `M${cx-3},19 Q${cx},17 ${cx+3},19`,
    `M${cx-3},19 Q${cx},19 ${cx+3},19`,
    `M${cx-3},18.5 Q${cx},21 ${cx+3},18.5`,
    `M${cx-3.5},18 Q${cx},21.5 ${cx+3.5},18`,
    `M${cx-4},17.5 Q${cx},22 ${cx+4},17.5`
  ][stageIdx];
  const crown = stageIdx===4 ? `<polygon points="${cx-7},5 ${cx-4},0 ${cx},4 ${cx+4},0 ${cx+7},5" fill="#fbbf24" stroke="#b45309" stroke-width="0.6"/>` : '';
  return `<svg viewBox="0 0 60 76" xmlns="http://www.w3.org/2000/svg">
    ${crown}${hairSvg}
    <circle cx="${cx}" cy="15" r="8" fill="${skin}"/>
    <circle cx="${cx-2.5}" cy="14.5" r="0.9" fill="#1e293b"/>
    <circle cx="${cx+2.5}" cy="14.5" r="0.9" fill="#1e293b"/>
    <path d="${smile}" stroke="#7c2d12" stroke-width="1.2" fill="none" stroke-linecap="round"/>
    <path d="M${cx-shW/2},${shY} L${cx+shW/2},${shY} L${cx+waistW/2},${hipY} L${cx-waistW/2},${hipY} Z" fill="${top}"/>
    <rect x="${cx-torsoW/3}" y="${hipY}" width="${(torsoW/3)*2}" height="18" rx="4" fill="${bot}"/>
    <line x1="${cx}" y1="${hipY+3}" x2="${cx}" y2="${hipY+18}" stroke="rgba(255,255,255,0.22)" stroke-width="1.3"/>
  </svg>`;
}

function renderEvolution(){
  const info = getEvoStageInfo(journeyDay);
  evo_badge.innerText = info.title;
  const chipSt = document.getElementById('chip_stage');
  if(chipSt) chipSt.innerText = '🏆 ' + info.title;
  const stages = [
    {lbl:'1. Gün', sub:'Başlangıç', mood:'😮‍💨'},
    {lbl:'14. Gün', sub:'Toparlanma', mood:'🙂'},
    {lbl:'30. Gün', sub:'Fit Adım', mood:'😄'},
    {lbl:'60. Gün', sub:'Atletik', mood:'💪'},
    {lbl:'90. Gün', sub:'Zirve Form', mood:'👑'}
  ];
  evo_stages.innerHTML = stages.map((st,i)=>{
    const cls = i===info.idx ? 'current' : (i<info.idx ? 'unlocked' : '');
    return `<div class="estage ${cls}">
      <span class="mood-tag">${st.mood}</span>
      ${charSvg(i, prof.g)}
      <span class="elbl">${st.lbl}</span>
      <span class="esub">${st.sub}</span>
    </div>`;
  }).join('');
}

function openDatePicker(){
  if(sel_date.showPicker){ sel_date.showPicker(); } else { sel_date.focus(); sel_date.click(); }
}

function onDateChange(){
  if(!sel_date.value) return;
  currentActiveDate = sel_date.value;
  localStorage.setItem('dl_last_date_' + uid, currentActiveDate);
  save_banner.classList.add('hidden');
  loadLogs();
}

function goPrevDay(){
  const d = new Date((currentActiveDate || todayStr()) + 'T12:00:00');
  d.setDate(d.getDate() - 1);
  currentActiveDate = d.toISOString().slice(0,10);
  sel_date.value = currentActiveDate;
  localStorage.setItem('dl_last_date_' + uid, currentActiveDate);
  save_banner.classList.add('hidden');
  loadLogs();
}

function goNextDay(){
  const d = new Date((currentActiveDate || todayStr()) + 'T12:00:00');
  d.setDate(d.getDate() + 1);
  currentActiveDate = d.toISOString().slice(0,10);
  sel_date.value = currentActiveDate;
  localStorage.setItem('dl_last_date_' + uid, currentActiveDate);
  save_banner.classList.add('hidden');
  loadLogs();
}

async function saveDayExplicit(){
  const dt = currentActiveDate || todayStr();
  const r = await api('/api/save_day', { uid, date: dt });
  if(r.ok){
    localStorage.setItem('dl_last_date_' + uid, dt);
    save_banner_txt.innerText = `✅ ${formatTrDate(dt)} kaydedildi! Toplam: ${Math.round(r.cal)} kcal • ${r.meal_count} öğün • ${r.water_ml} ml su`;
    save_banner.classList.remove('hidden');
    await loadLogs();
  }
}

async function loadFoods(selectName=''){
  const r = await api('/api/foods',{});
  allFoods = r.foods;
  filterFoods(selectName);
}

function filterFoods(selectName=''){
  const q = normTr(fsearch.value);
  filteredFoods = allFoods.filter(f => !q || normTr(f.name).includes(q));
  if(!filteredFoods.length){
    sf.innerHTML = `<option value="">-- Eşleşen besin yok (İnternetten veya Barkodla ekle) --</option>`;
    pbar.innerHTML = `<div style="text-align:center;color:var(--text-muted);font-size:13px">Listede bulunamadı. Yukarıdan "📷 Barkod Okut" veya "🔍 İnternetten Bul" butonuna tıklayabilirsin.</div>`;
    return;
  }
  sf.innerHTML = filteredFoods.map((f,i)=>`<option value="${i}">${f.name} (${f.cal} kcal/100g)</option>`).join('');
  if(selectName){
    const idxMatch = filteredFoods.findIndex(f => normTr(f.name) === normTr(selectName));
    if(idxMatch >= 0) sf.value = String(idxMatch);
  }
  prev();
}

function onUnitChange(){
  const uVal = +sunit.value;
  ig.value = uVal === 1 ? 100 : 1;
  prev();
}

function prev(){
  const f = filteredFoods[+sf.value];
  if(!f){ pbar.innerHTML=''; return; }
  const qty = Math.max(0, +ig.value || 0);
  const unitG = +sunit.value;
  const totalG = qty * unitG;
  const k = totalG / 100;
  const uLabel = sunit.options[sunit.selectedIndex].dataset.label;
  pbar.innerHTML = `
    <div class="prev-head"><b>${f.name}</b> — ${qty} ${uLabel} (Toplam <b>${Math.round(totalG)} g</b>) için besin değerleri:</div>
    <div class="prev-grid">
      <div class="pcard"><span style="color:#10b981">KALORİ</span><b style="color:#10b981">${(f.cal*k).toFixed(0)} kcal</b></div>
      <div class="pcard"><span style="color:#3b82f6">PROTEİN</span><b style="color:#3b82f6">${(f.p*k).toFixed(1)} g</b></div>
      <div class="pcard"><span style="color:#f97316">KARB</span><b style="color:#f97316">${(f.c*k).toFixed(1)} g</b></div>
      <div class="pcard"><span style="color:#eab308">YAĞ</span><b style="color:#eab308">${(f.f*k).toFixed(1)} g</b></div>
      <div class="pcard"><span style="color:#ef4444">ŞEKER</span><b style="color:#ef4444">${(f.s*k).toFixed(1)} g</b></div>
    </div>`;
}

function toggleOnlinePanel(){
  nfb.classList.toggle('hidden');
  if(!nfb.classList.contains('hidden')) oq.focus();
}

function onOnlineInput(){
  clearTimeout(searchTimer);
  const q = oq.value.trim();
  if(!q){ ores.innerHTML=''; return; }
  searchTimer = setTimeout(()=>searchOnline(false), 350);
}

async function searchOnline(manual){
  const q = oq.value.trim();
  if(!q) return;
  const token = ++activeSearchToken;
  ores.innerHTML = `<div style="font-size:13px;color:var(--text-muted);padding:8px">🔎 "${q}" aranıyor...</div>`;
  const r = await api('/api/search_online', {q});
  if(token !== activeSearchToken) return;
  onlineItems = r.items || [];
  if(!onlineItems.length){
    ores.innerHTML = `<div style="font-size:13px;color:#f59e0b;padding:8px">Sonuç bulunamadı. Aşağıdaki 2. bölümden kendin ekleyebilirsin.</div>`;
    return;
  }
  ores.innerHTML = onlineItems.map((it,i)=>`
    <div class="online-item">
      <div>
        <b>${it.name}</b><span class="badge ${it.src==='İnternet'?'web':''}">${it.src}</span>
        <div style="font-size:12px;color:var(--text-sub)">${it.cal} kcal • P:${it.p}g • K:${it.c}g • Y:${it.f}g • Ş:${it.s}g (100g)</div>
      </div>
      <button class="sm" onclick="pickOnline(${i})">Listeye Ekle</button>
    </div>`).join('');
}

async function pickOnline(i){
  const it = onlineItems[i];
  if(!it) return;
  await api('/api/fadd', {name:it.name, cal:it.cal, p:it.p, c:it.c, f:it.f, s:it.s});
  fsearch.value = '';
  await loadFoods(it.name);
  nfb.classList.add('hidden');
}

async function addFood(){
  if(!nfn.value.trim() || !nfc.value){ alert('Besin adı ve 100g kalorisi zorunludur.'); return; }
  const nm = nfn.value.trim();
  await api('/api/fadd', {name:nm, cal:+nfc.value, p:+nfp.value||0, c:+nfcb.value||0, f:+nff.value||0, s:+nfs.value||0});
  nfn.value=''; nfc.value=''; nfp.value=''; nfcb.value=''; nff.value=''; nfs.value='';
  fsearch.value = '';
  await loadFoods(nm);
  nfb.classList.add('hidden');
}

/* ==================== BARKOD TARAYICI ==================== */
async function openBarcodeModal(){
  barcode_modal.classList.remove('hidden');
  barcode_not_found.classList.add('hidden');
  barcode_manual.value = '';
  lastScannedCode = '';
  barcodeBusy = false;
  barcode_status.style.color = 'var(--text-sub)';
  barcode_status.innerText = 'Kamera açılıyor...';

  try{
    if(!html5Qr) html5Qr = new Html5Qrcode('barcode_reader');
    await html5Qr.start(
      { facingMode: 'environment' },
      { fps: 12, qrbox: { width: 260, height: 130 } },
      async (decodedText) => {
        if(barcodeBusy) return;
        const clean = decodedText.trim();
        if(!clean || clean === lastScannedCode) return;
        lastScannedCode = clean;
        barcode_manual.value = clean;
        await handleBarcodeLookup(clean);
      },
      () => {}
    );
    barcode_status.innerText = 'Kamerayı ürün barkoduna tut...';
  }catch(err){
    barcode_status.style.color = '#f59e0b';
    barcode_status.innerText = 'Kamera açılamadı (mobilde HTTPS gerekir). Barkodu aşağıya elle yazabilirsin.';
  }
}

async function stopBarcodeCamera(){
  if(html5Qr && html5Qr.isScanning){
    try{ await html5Qr.stop(); }catch(e){}
  }
}

async function closeBarcodeModal(){
  await stopBarcodeCamera();
  barcode_modal.classList.add('hidden');
}

async function submitManualBarcode(){
  const code = barcode_manual.value.trim();
  if(!code){ barcode_status.innerText = 'Lütfen barkod numarası gir.'; return; }
  await handleBarcodeLookup(code);
}

async function handleBarcodeLookup(code){
  barcodeBusy = true;
  barcode_not_found.classList.add('hidden');
  barcode_status.style.color = '#38bdf8';
  barcode_status.innerText = `🔍 ${code} aranıyor ve besinlere kaydediliyor...`;

  try{
    const r = await api('/api/barcode', { code });
    if(r.found && r.food){
      await stopBarcodeCamera();
      barcode_status.style.color = '#10b981';
      barcode_status.innerText = `✅ Bulundu ve kaydedildi: ${r.food.name}`;
      fsearch.value = '';
      await loadFoods(r.food.name);
      setTimeout(() => closeBarcodeModal(), 700);
    } else {
      barcode_status.style.color = '#f59e0b';
      barcode_status.innerText = `⚠️ ${code} veritabanında bulunamadı. Aşağıdan 1 kere kaydedebilirsin.`;
      bm_name.value = ''; bm_cal.value = ''; bm_p.value = ''; bm_c.value = ''; bm_f.value = '';
      barcode_not_found.classList.remove('hidden');
    }
  }catch(e){
    barcode_status.style.color = '#ef4444';
    barcode_status.innerText = 'Bağlantı hatası: ' + e;
  }
  barcodeBusy = false;
}

async function saveManualBarcodeFood(){
  const code = barcode_manual.value.trim();
  const name = bm_name.value.trim();
  const cal = parseFloat(bm_cal.value);
  if(!code || !name || isNaN(cal)){
    barcode_status.style.color = '#ef4444';
    barcode_status.innerText = 'Ürün adı ve 100g kalori zorunludur.';
    return;
  }
  await api('/api/fadd', {
    name, cal,
    p: parseFloat(bm_p.value) || 0,
    c: parseFloat(bm_c.value) || 0,
    f: parseFloat(bm_f.value) || 0,
    s: 0,
    barcode: code
  });
  await loadFoods(name);
  await closeBarcodeModal();
}

/* ==================== ÖĞÜN & VERİ İŞLEMLERİ ==================== */
async function addLog(){
  const f = filteredFoods[+sf.value];
  if(!f) return;
  const qty = Math.max(0.1, +ig.value || 1);
  const unitG = +sunit.value;
  const grams = +(qty * unitG).toFixed(1);
  const uLabel = sunit.options[sunit.selectedIndex].dataset.label;
  const unit_txt = unitG === 1 ? `${grams}g` : `${qty} ${uLabel} (${Math.round(grams)}g)`;
  await api('/api/ladd',{
    uid, meal:sm_meal.value, fid:f.id, g:grams, unit_txt,
    dt: currentActiveDate || todayStr()
  });
  await loadLogs();
}

async function quickAddFood(fid, name){
  await api('/api/ladd',{
    uid, meal:sm_meal.value, fid, g:100, unit_txt:'100g',
    dt: currentActiveDate || todayStr()
  });
  await loadLogs();
}

async function addWater(delta){
  await api('/api/water',{uid, dt:currentActiveDate || todayStr(), delta});
  await loadLogs();
}

async function logWeight(){
  const val = parseFloat(new_w.value);
  if(!val || val < 20 || val > 350){ alert('Lütfen geçerli bir kilo girin.'); return; }
  await api('/api/weight_log', {uid, w:val, dt:currentActiveDate || todayStr()});
  new_w.value = '';
  prof.w = val;
  await loadLogs();
}

async function loadLogs(){
  const dt = currentActiveDate || todayStr();
  sel_date.value = dt;
  active_date_lbl.innerText = `— ${formatTrDate(dt)}`;
  const r = await api('/api/logs',{uid, dt});
  myLogs = r.logs || [];
  waterMl = r.water_ml || 0;
  streakDays = r.streak || [];
  flameHistory = r.flame_history || [];
  frequentFoods = r.frequent_foods || [];
  weightList = r.weights || [];
  journeyDay = r.journey_day || 1;
  startDate = r.start_date || dt;
  if(r.streak_24h) streak24State = r.streak_24h;
  update24hBadge();

  if(r.coach_note){
    coach_note_text.innerText = r.coach_note;
    coach_note_banner.classList.remove('hidden');
  } else {
    coach_note_banner.classList.add('hidden');
  }

  if(frequentFoods.length){
    quick_foods_bar.classList.remove('hidden');
    quick_foods_bar.innerHTML = `<span style="font-size:12px;font-weight:800;color:#10b981">⚡ Sık Yediklerin (Tek Tıkla 100g Ekle):</span>` +
      frequentFoods.map(ff => `<button type="button" class="qchip" onclick="quickAddFood(${ff.id},'${ff.name.replace(/'/g,"\\'")}')">+ ${ff.name}</button>`).join('');
  } else {
    quick_foods_bar.classList.add('hidden');
  }

  renderEvolution();
  renderWater();
  renderWeights();
  renderStreak();
  renderMeals();
}

function renderWater(){
  const goal = Math.round(prof.w * 35);
  const pct = Math.min(100, Math.round((waterMl / Math.max(1,goal)) * 100));
  w_cur.innerText = waterMl;
  w_goal.innerText = goal;
  w_pct.innerText = pct + '%';
  w_pct_badge.innerText = pct + '%';
  w_wave.style.height = pct + '%';
  w_glasses.innerText = `${(waterMl/200).toFixed(1)} Bardak içildi`;
}

function renderWeights(){
  if(!weightList.length){
    cur_weight_big.innerText = prof.w + ' kg';
    w_diff.innerText = 'Başlangıç';
    weight_hist.innerHTML = '';
    return;
  }
  const latest = weightList[0].w;
  const first = weightList[weightList.length-1].w;
  const diff = +(latest - first).toFixed(1);
  cur_weight_big.innerText = latest + ' kg';
  w_diff.innerText = diff === 0 ? 'Değişim yok' : (diff > 0 ? `+${diff} kg` : `${diff} kg`);
  weight_hist.innerHTML = weightList.slice(0,6).map(x=>`<div class="wrow"><span>📅 ${formatTrDate(x.dt)}</span><b>${x.w} kg</b></div>`).join('');
}

function renderStreak(){
  const litCount = streakDays.filter(x=>x.lit).length;
  streak_count.innerText = `(${litCount}/7)`;
  total_flames_badge.innerText = flameHistory.length;
  streak_days.innerHTML = streakDays.map(d=>{
    const isSel = d.dt === currentActiveDate;
    const cls = `${d.lit?'lit':(d.over?'over':(d.cal>0?'hasdata':''))} ${isSel?'selected':''}`;
    const icon = d.lit ? '<span class="flame">🔥</span>' : (d.over ? '<span class="flame">⚠️</span>' : '<span class="empty-slot"></span>');
    return `<div class="sday ${cls}" onclick="jumpToDate('${d.dt}')">
      ${icon}
      <span class="dnum">${d.dnum}</span>
      <span class="dname">${d.dname}</span>
      <span class="dcal">${d.cal>0?Math.round(d.cal)+'k':'-'}</span>
    </div>`;
  }).join('');
}

function jumpToDate(dt){
  currentActiveDate = dt;
  sel_date.value = dt;
  localStorage.setItem('dl_last_date_' + uid, dt);
  save_banner.classList.add('hidden');
  loadLogs();
}

function renderMeals(){
  const meals = ['Kahvaltı','Öğle Yemeği','Akşam Yemeği','Aperatif / Diğer'];
  let tCal=0, tP=0, tC=0, tF=0, tS=0;
  myLogs.forEach(x=>{ tCal+=x.cal; tP+=x.p; tC+=x.c; tF+=x.f; tS+=x.s; });

  rtaken.innerText = Math.round(tCal) + ' kcal';
  const rem = Math.round(prof.cal - tCal);
  rrem.innerText = (rem >= 0 ? rem : `+${Math.abs(rem)}`) + ' kcal';
  rrem.style.color = rem >= 0 ? '#10b981' : '#ef4444';

  mp.innerText = tP.toFixed(1) + 'g';
  mc.innerText = tC.toFixed(1) + 'g';
  mf.innerText = tF.toFixed(1) + 'g';
  ms.innerText = tS.toFixed(1) + 'g';
  mp_t.innerText = `Hedef: ${Math.round(prof.cal*0.25/4)}g`;
  mc_t.innerText = `Hedef: ${Math.round(prof.cal*0.45/4)}g`;
  mf_t.innerText = `Hedef: ${Math.round(prof.cal*0.30/9)}g`;
  ms_t.innerText = `Limit: <${Math.round(prof.cal*0.10/4)}g`;

  mgrid.innerHTML = meals.map(mn=>{
    const items = myLogs.filter(x=>x.meal===mn);
    const mCal = items.reduce((a,b)=>a+b.cal,0);
    const rows = items.length
      ? items.map(x=>`
          <div class="mitem">
            <div>
              <b>${x.name}</b> <span style="color:var(--text-muted);font-size:12px">(${x.unit_txt})</span>
              <div style="font-size:11px;color:var(--text-sub)">P:${x.p.toFixed(1)}g • K:${x.c.toFixed(1)}g • Y:${x.f.toFixed(1)}g</div>
            </div>
            <div style="display:flex;align-items:center;gap:6px">
              <b style="color:#10b981">${Math.round(x.cal)} kcal</b>
              <button class="del sm" style="padding:4px 8px" onclick="delLog(${x.id})">✕</button>
            </div>
          </div>`).join('')
      : `<div style="color:var(--text-muted);font-size:13px;padding:6px 0">Henüz besin eklenmedi.</div>`;
    return `<div class="mcard"><div class="mhead"><b>${mn}</b><span style="color:#10b981;font-weight:800">${Math.round(mCal)} kcal</span></div>${rows}</div>`;
  }).join('');
}

async function delLog(lid){
  await api('/api/ldel',{uid, id:lid, dt:currentActiveDate || todayStr()});
  await loadLogs();
}

function openProfileModal(){
  const gTxt = prof.gl==='lose'?'Kilo Verme':(prof.gl==='gain'?'Kilo Alma':'Kilo Koruma');
  prof_modal_body.innerHTML = `
    <div class="pstat-grid">
      <div class="pstat"><span>BOY</span><b>${prof.h} cm</b></div>
      <div class="pstat"><span>KİLO</span><b>${prof.w} kg</b></div>
      <div class="pstat"><span>YAŞ</span><b>${prof.a}</b></div>
      <div class="pstat"><span>BRANŞ</span><b>${prof.pr}</b></div>
      <div class="pstat"><span>HEDEF</span><b>${gTxt}</b></div>
      <div class="pstat"><span>GÜNLÜK KALORİ</span><b style="color:#10b981">${prof.cal} kcal</b></div>
    </div>
    <div style="font-size:13px;color:var(--text-sub)">Başlangıç Tarihi: <b>${formatTrDate(startDate)}</b> • Yolculuk Günü: <b>${journeyDay}. Gün</b></div>
  `;
  prof_modal.classList.remove('hidden');
}
function closeProfileModal(){ prof_modal.classList.add('hidden'); }

function openFlameHistoryModal(){
  if(!flameHistory.length){
    flame_modal_body.innerHTML = `<div style="text-align:center;color:var(--text-muted);padding:16px">Henüz kayıtlı gün yok.</div>`;
  } else {
    flame_modal_body.innerHTML = flameHistory.map(h=>`
      <div class="hist-row ${h.lit?'lit':''}" style="cursor:pointer" onclick="closeFlameHistoryModal();jumpToDate('${h.dt}')">
        <div style="display:flex;justify-content:space-between;align-items:center">
          <b>${h.lit?'🔥':'📅'} ${formatTrDate(h.dt)}</b>
          <span style="color:#10b981;font-weight:800">${Math.round(h.cal)} kcal • ${h.water_ml} ml</span>
        </div>
        <div class="hist-foods">${(h.foods && h.foods.length)?h.foods.join(', '):'Sadece su kaydı'}</div>
      </div>`).join('');
  }
  flame_modal.classList.remove('hidden');
}
function closeFlameHistoryModal(){ flame_modal.classList.add('hidden'); }

async function openWeeklyReportModal(){
  report_modal.classList.remove('hidden');
  await renderReportTab('week');
}
function closeWeeklyReportModal(){ report_modal.classList.add('hidden'); }

async function renderReportTab(m){
  rep_t1.classList.toggle('active', m==='week');
  rep_t2.classList.toggle('active', m==='month');
  report_modal_body.innerHTML = `<div style="text-align:center;padding:18px;color:var(--text-muted)">Yükleniyor...</div>`;
  const r = await api('/api/weekly_report', {uid, mode:m});
  const days = r.days || [];
  const maxCal = Math.max(prof.cal + 300, ...days.map(d=>d.cal), 1);
  const bars = days.map(d=>{
    const hPct = Math.max(4, Math.round((d.cal/maxCal)*100));
    const cls = d.lit?'lit':(d.cal>prof.cal+250?'over':'');
    return `<div class="mbar ${cls}" style="height:${hPct}%" title="${formatTrDate(d.dt)}: ${Math.round(d.cal)} kcal"></div>`;
  }).join('');
  report_modal_body.innerHTML = `
    <div class="pstat-grid">
      <div class="pstat"><span>ORTALAMA KALORİ</span><b style="color:#3b82f6">${Math.round(r.avg_cal)} kcal</b></div>
      <div class="pstat"><span>ORTALAMA PROTEİN</span><b style="color:#10b981">${r.avg_p} g</b></div>
      <div class="pstat"><span>ORTALAMA SU</span><b style="color:#38bdf8">${Math.round(r.avg_water)} ml</b></div>
    </div>
    <div class="mini-bars">${bars}</div>
    <div style="font-size:12px;color:var(--text-muted);text-align:center">Yeşil: Hedefte • Kırmızı: Aşım • Mavi: Normal/Eksik</div>
  `;
}

/* ==================== GEMINI AI ASİSTAN ==================== */
function toggleAiChat(){
  ai_chat_box.classList.toggle('hidden');
  if(!ai_chat_box.classList.contains('hidden')) setTimeout(()=>ai_inp.focus(), 80);
}
function askAiQuick(q){
  ai_inp.value = q;
  sendAiMsg();
}
async function sendAiMsg(){
  const txt = ai_inp.value.trim();
  if(!txt) return;
  ai_inp.value = '';
  const uDiv = document.createElement('div');
  uDiv.className = 'ai-msg usr';
  uDiv.innerText = txt;
  ai_msgs.appendChild(uDiv);

  const bDiv = document.createElement('div');
  bDiv.className = 'ai-msg bot';
  bDiv.innerText = 'Düşünüyorum...';
  ai_msgs.appendChild(bDiv);
  ai_msgs.scrollTop = ai_msgs.scrollHeight;

  const r = await api('/api/ai_chat', { uid, dt: currentActiveDate || todayStr(), msg: txt });
  bDiv.innerText = r.reply || 'Şu an yanıt verilemiyor.';
  ai_msgs.scrollTop = ai_msgs.scrollHeight;
}
</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        if self.path.startswith("/api/admin_backup"):
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            tok = (qs.get("token") or [""])[0]
            if tok != hp(ADMIN_PASS):
                self.send_response(403); self.end_headers()
                self.wfile.write(b"Yetkisiz")
                return
            with DB_LOCK:
                raw = json.dumps(load_json_db(), ensure_ascii=False, indent=2).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Disposition", f'attachment; filename="diyetlover_yedek_{date.today().isoformat()}.json"')
            self.end_headers()
            self.wfile.write(raw)
            return

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML.encode("utf-8"))

    def do_POST(self):
        ln = int(self.headers.get("Content-Length", 0))
        d = json.loads(self.rfile.read(ln).decode("utf-8") or "{}")
        res = {}

        if self.path == "/api/admin_login":
            if d.get("pass") == ADMIN_PASS:
                res = {"ok": True, "token": hp(ADMIN_PASS)}
            else:
                res = {"err": "Hatalı yönetici şifresi!"}

        elif self.path == "/api/admin_overview":
            if d.get("token") != hp(ADMIN_PASS):
                res = {"err": "Yetkisiz erişim!"}
            else:
                dt = d.get("date") or date.today().isoformat()
                with DB_LOCK:
                    data = load_json_db()
                    students = []
                    for u in data["users"]:
                        uid_s = str(u["id"])
                        p = u.get("profile") or {}
                        day_obj = data["days"].get(uid_s, {}).get(dt, {"meals": [], "water_ml": 0})
                        meals = day_obj.get("meals", [])
                        cal_t = round(sum(m["cal"] for m in meals), 1)
                        tp = round(sum(m["p"] for m in meals), 1)
                        tc = round(sum(m["c"] for m in meals), 1)
                        tf = round(sum(m["f"] for m in meals), 1)
                        w_ml = day_obj.get("water_ml", 0)
                        w_list = data["weights"].get(uid_s, [])
                        cur_w = w_list[-1]["w"] if w_list else p.get("w", 0)
                        start_w = w_list[0]["w"] if w_list else p.get("w", 0)
                        st24 = check_and_touch_24h_streak(data, uid_s, touch=False)
                        students.append({
                            "id": u["id"],
                            "username": u["u"],
                            "program": p.get("pr", "Standart"),
                            "goal": p.get("gl", "maintain"),
                            "cur_weight": cur_w,
                            "start_weight": start_w,
                            "cal_taken": cal_t,
                            "cal_target": p.get("cal", 2000),
                            "p": tp, "c": tc, "f": tf,
                            "water_ml": w_ml,
                            "water_goal": round(cur_w * 35),
                            "meal_count": len(meals),
                            "flame_ok": is_flame_earned(cal_t, p.get("cal", 2000)),
                            "start_date": u.get("start_date", dt),
                            "streak_count": st24["streak_count"],
                            "streak_expired": st24["expired"],
                        })
                    res = {"students": students}

        elif self.path == "/api/admin_student_detail":
            if d.get("token") != hp(ADMIN_PASS):
                res = {"err": "Yetkisiz erişim!"}
            else:
                uid_s = str(d.get("uid"))
                dt = d.get("date") or date.today().isoformat()
                with DB_LOCK:
                    data = load_json_db()
                    u = next((x for x in data["users"] if str(x["id"]) == uid_s), None)
                    if not u:
                        res = {"err": "Öğrenci bulunamadı."}
                    else:
                        p = u.get("profile") or {}
                        day_obj = data["days"].get(uid_s, {}).get(dt, {"meals": [], "water_ml": 0})
                        meals = day_obj.get("meals", [])
                        w_list = sorted(data["weights"].get(uid_s, []), key=lambda x: x["dt"], reverse=True)
                        cur_w = w_list[0]["w"] if w_list else p.get("w", 0)
                        res = {
                            "student": {
                                "id": u["id"], "username": u["u"],
                                "cur_weight": cur_w, "cal_target": p.get("cal", 2000)
                            },
                            "meals": meals,
                            "cal_taken": round(sum(m["cal"] for m in meals), 1),
                            "water_ml": day_obj.get("water_ml", 0),
                            "weights": w_list,
                            "coach_note": data["coach_notes"].get(uid_s, "")
                        }

        elif self.path == "/api/admin_set_note":
            if d.get("token") != hp(ADMIN_PASS):
                res = {"err": "Yetkisiz erişim!"}
            else:
                with DB_LOCK:
                    data = load_json_db()
                    data["coach_notes"][str(d["uid"])] = str(d.get("note", "")).strip()
                    save_json_db(data)
                res = {"ok": True}

        elif self.path == "/api/admin_delete_user":
            if d.get("token") != hp(ADMIN_PASS):
                res = {"err": "Yetkisiz erişim!"}
            else:
                uid_s = str(d.get("uid"))
                with DB_LOCK:
                    data = load_json_db()
                    data["users"] = [x for x in data["users"] if str(x["id"]) != uid_s]
                    data["days"].pop(uid_s, None)
                    data["weights"].pop(uid_s, None)
                    data["streak_state"].pop(uid_s, None)
                    data["coach_notes"].pop(uid_s, None)
                    save_json_db(data)
                res = {"ok": True}

        elif self.path == "/api/register":
            uname = (d.get("u") or "").strip()
            pw = d.get("p") or ""
            if not uname or not pw:
                res = {"err": "Kullanıcı adı ve şifre gerekli."}
            else:
                with DB_LOCK:
                    data = load_json_db()
                    if any(norm_tr(x["u"]) == norm_tr(uname) for x in data["users"]):
                        res = {"err": "Bu kullanıcı adı zaten alınmış."}
                    else:
                        new_id = max([x["id"] for x in data["users"]], default=0) + 1
                        data["users"].append({
                            "id": new_id, "u": uname, "p": hp(pw),
                            "profile": None, "start_date": date.today().isoformat()
                        })
                        save_json_db(data)
                        res = {"uid": new_id}

        elif self.path == "/api/login":
            uname = (d.get("u") or "").strip()
            pw = d.get("p") or ""
            with DB_LOCK:
                data = load_json_db()
                u = next((x for x in data["users"] if norm_tr(x["u"]) == norm_tr(uname) and x["p"] == hp(pw)), None)
                if not u:
                    res = {"err": "Kullanıcı adı veya şifre hatalı."}
                else:
                    check_and_touch_24h_streak(data, str(u["id"]), touch=True)
                    save_json_db(data)
                    res = {"uid": u["id"], "u": u["u"], "profile": u.get("profile")}

        elif self.path == "/api/prof":
            bmr, cal = calc(float(d["w"]), float(d["h"]), int(d["a"]), d["g"], float(d["act"]), d["gl"])
            prof = {
                "w": float(d["w"]), "h": float(d["h"]), "a": int(d["a"]),
                "g": d["g"], "act": float(d["act"]), "pr": d["pr"], "gl": d["gl"],
                "bmr": bmr, "cal": cal
            }
            with DB_LOCK:
                data = load_json_db()
                uid_s = str(d["uid"])
                u = next((x for x in data["users"] if str(x["id"]) == uid_s), None)
                if not u:
                    res = {"err": "Kullanıcı bulunamadı."}
                else:
                    u["profile"] = prof
                    wl = data["weights"].setdefault(uid_s, [])
                    td = date.today().isoformat()
                    if not wl:
                        wl.append({"dt": td, "w": prof["w"]})
                    save_json_db(data)
                    res = {"profile": prof}

        elif self.path == "/api/foods":
            with DB_LOCK:
                data = load_json_db()
                res = {"foods": data["foods"]}

        elif self.path == "/api/search_online":
            res = {"items": search_online_foods(d.get("q", ""))}

        elif self.path == "/api/barcode":
            found = lookup_barcode_food(d.get("code", ""))
            res = {"found": bool(found), "food": found}

        elif self.path == "/api/fadd":
            with DB_LOCK:
                data = load_json_db()
                nm = str(d.get("name", "")).strip()
                bc = str(d.get("barcode", "")).strip()
                nk = norm_tr(nm)
                existing = next((x for x in data["foods"] if norm_tr(x["name"]) == nk), None)
                if existing:
                    if bc:
                        existing["barcode"] = bc
                else:
                    new_fid = max([x["id"] for x in data["foods"]], default=0) + 1
                    data["foods"].append({
                        "id": new_fid,
                        "name": nm,
                        "cal": round(float(d.get("cal", 0)), 1),
                        "p": round(float(d.get("p", 0)), 1),
                        "c": round(float(d.get("c", 0)), 1),
                        "f": round(float(d.get("f", 0)), 1),
                        "s": round(float(d.get("s", 0)), 1),
                        "barcode": bc,
                    })
                save_json_db(data)
            res = {"ok": True}

        elif self.path == "/api/ladd":
            with DB_LOCK:
                data = load_json_db()
                uid_s = str(d["uid"])
                dt = d.get("dt") or date.today().isoformat()
                fid = int(d["fid"])
                g = float(d["g"])
                food = next((x for x in data["foods"] if x["id"] == fid), None)
                if food:
                    day_obj = get_user_day(data, uid_s, dt)
                    k = g / 100.0
                    new_lid = max([m["id"] for m in day_obj["meals"]], default=0) + 1
                    day_obj["meals"].append({
                        "id": new_lid, "meal": d["meal"], "fid": fid,
                        "name": food["name"], "g": g, "unit_txt": d.get("unit_txt", f"{int(g)}g"),
                        "cal": round(food["cal"] * k, 1),
                        "p": round(food["p"] * k, 1),
                        "c": round(food["c"] * k, 1),
                        "f": round(food["f"] * k, 1),
                        "s": round(food["s"] * k, 1),
                    })
                    check_and_touch_24h_streak(data, uid_s, touch=True)
                    save_json_db(data)
            res = {"ok": True}

        elif self.path == "/api/ldel":
            with DB_LOCK:
                data = load_json_db()
                day_obj = get_user_day(data, str(d["uid"]), d.get("dt") or date.today().isoformat())
                day_obj["meals"] = [m for m in day_obj["meals"] if m["id"] != int(d["id"])]
                save_json_db(data)
            res = {"ok": True}

        elif self.path == "/api/water":
            with DB_LOCK:
                data = load_json_db()
                day_obj = get_user_day(data, str(d["uid"]), d.get("dt") or date.today().isoformat())
                day_obj["water_ml"] = max(0, day_obj.get("water_ml", 0) + int(d.get("delta", 0)))
                save_json_db(data)
            res = {"ok": True}

        elif self.path == "/api/weight_log":
            with DB_LOCK:
                data = load_json_db()
                uid_s = str(d["uid"])
                dt = d.get("dt") or date.today().isoformat()
                w_val = round(float(d["w"]), 1)
                wl = data["weights"].setdefault(uid_s, [])
                existing = next((x for x in wl if x["dt"] == dt), None)
                if existing:
                    existing["w"] = w_val
                else:
                    wl.append({"dt": dt, "w": w_val})
                u = next((x for x in data["users"] if str(x["id"]) == uid_s), None)
                if u and u.get("profile"):
                    u["profile"]["w"] = w_val
                save_json_db(data)
            res = {"ok": True}

        elif self.path == "/api/save_day":
            with DB_LOCK:
                data = load_json_db()
                day_obj = get_user_day(data, str(d["uid"]), d.get("date") or date.today().isoformat())
                save_json_db(data)
                meals = day_obj.get("meals", [])
                res = {
                    "ok": True,
                    "cal": sum(m["cal"] for m in meals),
                    "meal_count": len(meals),
                    "water_ml": day_obj.get("water_ml", 0),
                }

        elif self.path == "/api/logs":
            with DB_LOCK:
                data = load_json_db()
                uid_s = str(d["uid"])
                dt = d.get("dt") or date.today().isoformat()
                u = next((x for x in data["users"] if str(x["id"]) == uid_s), None)
                p = (u.get("profile") if u else None) or {"cal": 2000}
                cal_target = p.get("cal", 2000)
                day_obj = get_user_day(data, uid_s, dt)
                user_days = data["days"].get(uid_s, {})

                day_names = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
                cur_d = date.fromisoformat(dt)
                streak = []
                for i in range(6, -1, -1):
                    dd = cur_d - timedelta(days=i)
                    dds = dd.isoformat()
                    dd_obj = user_days.get(dds, {"meals": []})
                    c_sum = sum(m["cal"] for m in dd_obj.get("meals", []))
                    streak.append({
                        "dt": dds,
                        "dnum": dd.day,
                        "dname": day_names[dd.weekday()],
                        "cal": round(c_sum, 1),
                        "lit": is_flame_earned(c_sum, cal_target),
                        "over": c_sum > cal_target + 250,
                    })

                flame_history = []
                food_counter = Counter()
                for dds in sorted(user_days.keys(), reverse=True):
                    dd_obj = user_days[dds]
                    meals = dd_obj.get("meals", [])
                    w_ml = dd_obj.get("water_ml", 0)
                    if not meals and w_ml <= 0:
                        continue
                    c_sum = sum(m["cal"] for m in meals)
                    for m in meals:
                        food_counter[(m["fid"], m["name"])] += 1
                    flame_history.append({
                        "dt": dds,
                        "cal": round(c_sum, 1),
                        "water_ml": w_ml,
                        "lit": is_flame_earned(c_sum, cal_target),
                        "foods": [m["name"] for m in meals[:5]],
                    })

                frequent_foods = [{"id": k[0], "name": k[1]} for k, _ in food_counter.most_common(5)]
                wl = sorted(data["weights"].get(uid_s, []), key=lambda x: x["dt"], reverse=True)
                start_dt = (u.get("start_date") if u else None) or dt
                j_day = max(1, (cur_d - date.fromisoformat(start_dt)).days + 1)
                st24 = check_and_touch_24h_streak(data, uid_s, touch=False)

                res = {
                    "logs": day_obj["meals"],
                    "water_ml": day_obj["water_ml"],
                    "streak": streak,
                    "flame_history": flame_history,
                    "frequent_foods": frequent_foods,
                    "weights": wl,
                    "journey_day": j_day,
                    "start_date": start_dt,
                    "streak_24h": st24,
                    "coach_note": data["coach_notes"].get(uid_s, ""),
                }

        elif self.path == "/api/weekly_report":
            with DB_LOCK:
                data = load_json_db()
                uid_s = str(d["uid"])
                n_days = 30 if d.get("mode") == "month" else 7
                u = next((x for x in data["users"] if str(x["id"]) == uid_s), None)
                cal_target = ((u.get("profile") if u else None) or {}).get("cal", 2000)
                user_days = data["days"].get(uid_s, {})
                today_d = date.today()
                out = []
                for i in range(n_days - 1, -1, -1):
                    dds = (today_d - timedelta(days=i)).isoformat()
                    dd_obj = user_days.get(dds, {"meals": [], "water_ml": 0})
                    meals = dd_obj.get("meals", [])
                    c_sum = sum(m["cal"] for m in meals)
                    out.append({
                        "dt": dds,
                        "cal": round(c_sum, 1),
                        "p": round(sum(m["p"] for m in meals), 1),
                        "c": round(sum(m["c"] for m in meals), 1),
                        "f": round(sum(m["f"] for m in meals), 1),
                        "water_ml": dd_obj.get("water_ml", 0),
                        "meal_count": len(meals),
                        "lit": is_flame_earned(c_sum, cal_target),
                    })
                active = [x for x in out if x["cal"] > 0]
                res = {
                    "days": out,
                    "avg_cal": round(sum(x["cal"] for x in active) / len(active), 1) if active else 0,
                    "avg_p": round(sum(x["p"] for x in active) / len(active), 1) if active else 0,
                    "avg_water": round(sum(x["water_ml"] for x in out) / len(out), 1) if out else 0,
                }

        elif self.path == "/api/ai_chat":
            with DB_LOCK:
                data = load_json_db()
                uid_s = str(d["uid"])
                dt = d.get("dt") or date.today().isoformat()
                u = next((x for x in data["users"] if str(x["id"]) == uid_s), None)
                p = (u.get("profile") if u else None) or {}
                day_obj = get_user_day(data, uid_s, dt)
                meals = day_obj.get("meals", [])
                cal_t = round(sum(m["cal"] for m in meals), 1)
                tp = round(sum(m["p"] for m in meals), 1)
                tc = round(sum(m["c"] for m in meals), 1)
                tf = round(sum(m["f"] for m in meals), 1)
                w_ml = day_obj.get("water_ml", 0)
                ctx = (
                    f"Tarih: {dt}\n"
                    f"Kilo: {p.get('w', 0)} kg | Boy: {p.get('h', 0)} cm | Hedef: {p.get('gl', 'maintain')}\n"
                    f"Günlük Kalori Hedefi: {p.get('cal', 2000)} kcal | Alınan: {cal_t} kcal\n"
                    f"Makrolar: Protein {tp}g, Karb {tc}g, Yağ {tf}g\n"
                    f"Su: {w_ml} ml / Hedef {round(p.get('w', 70) * 35)} ml\n"
                    f"Bugün yenilenler: {', '.join(m['name'] for m in meals) or 'Henüz giriş yok'}"
                )
            res = call_gemini_ai(d.get("msg", ""), ctx)

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(res, ensure_ascii=False).encode("utf-8"))

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 8000))
    url = f"http://127.0.0.1:{port}"
    print(f"DiyetLover çalışıyor: {url}")
    if "PORT" not in os.environ:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
