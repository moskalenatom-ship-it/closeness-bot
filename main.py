# -*- coding: utf-8 -*-
"""
Бот курса «Язык близости: 12 вечеров» — MAX Bot API.
Тексты сценария хранятся в scenario.json на Яндекс Диске (публичная папка курса),
карточки — в MAX. Токен бота и секрет вебхука задаются переменными окружения.
"""
import json, os, time, traceback
from pathlib import Path
import requests
from flask import Flask, request, jsonify

MAX_API = "https://platform-api2.max.ru"
MAX_TOKEN = os.environ.get("MAX_BOT_TOKEN", "").strip()
MAX_SECRET = os.environ.get("MAX_SECRET", "").strip()
TEST_MODE = os.environ.get("TEST_MODE") == "1"

# Публичная папка Яндекс Диска со сценариями вечеров
DISK_PUBLIC_KEY = "https://disk.yandex.ru/d/dl-gL2IawWxLJQ"
SCENARIO_PATH = "/scenario.json"

RU_CA_PEM = """-----BEGIN CERTIFICATE-----
MIIFwjCCA6qgAwIBAgICEAAwDQYJKoZIhvcNAQELBQAwcDELMAkGA1UEBhMCUlUx
PzA9BgNVBAoMNlRoZSBNaW5pc3RyeSBvZiBEaWdpdGFsIERldmVsb3BtZW50IGFu
ZCBDb21tdW5pY2F0aW9uczEgMB4GA1UEAwwXUnVzc2lhbiBUcnVzdGVkIFJvb3Qg
Q0EwHhcNMjIwMzAxMjEwNDE1WhcNMzIwMjI3MjEwNDE1WjBwMQswCQYDVQQGEwJS
VTE/MD0GA1UECgw2VGhlIE1pbmlzdHJ5IG9mIERpZ2l0YWwgRGV2ZWxvcG1lbnQg
YW5kIENvbW11bmljYXRpb25zMSAwHgYDVQQDDBdSdXNzaWFuIFRydXN0ZWQgUm9v
dCBDQTCCAiIwDQYJKoZIhvcNAQEBBQADggIPADCCAgoCggIBAMfFOZ8pUAL3+r2n
qqE0Zp52selXsKGFYoG0GM5bwz1bSFtCt+AZQMhkWQheI3poZAToYJu69pHLKS6Q
XBiwBC1cvzYmUYKMYZC7jE5YhEU2bSL0mX7NaMxMDmH2/NwuOVRj8OImVa5s1F4U
zn4Kv3PFlDBjjSjXKVY9kmjUBsXQrIHeaqmUIsPIlNWUnimXS0I0abExqkbdrXbX
YwCOXhOO2pDUx3ckmJlCMUGacUTnylyQW2VsJIyIGA8V0xzdaeUXg0VZ6ZmNUr5Y
Ber/EAOLPb8NYpsAhJe2mXjMB/J9HNsoFMBFJ0lLOT/+dQvjbdRZoOT8eqJpWnVD
U+QL/qEZnz57N88OWM3rabJkRNdU/Z7x5SFIM9FrqtN8xewsiBWBI0K6XFuOBOTD
4V08o4TzJ8+Ccq5XlCUW2L48pZNCYuBDfBh7FxkB7qDgGDiaftEkZZfApRg2E+M9
G8wkNKTPLDc4wH0FDTijhgxR3Y4PiS1HL2Zhw7bD3CbslmEGgfnnZojNkJtcLeBH
BLa52/dSwNU4WWLubaYSiAmA9IUMX1/RpfpxOxd4Ykmhz97oFbUaDJFipIggx5sX
ePAlkTdWnv+RWBxlJwMQ25oEHmRguNYf4Zr/Rxr9cS93Y+mdXIZaBEE0KS2iLRqa
OiWBki9IMQU4phqPOBAaG7A+eP8PAgMBAAGjZjBkMB0GA1UdDgQWBBTh0YHlzlpf
BKrS6badZrHF+qwshzAfBgNVHSMEGDAWgBTh0YHlzlpfBKrS6badZrHF+qwshzAS
BgNVHRMBAf8ECDAGAQH/AgEEMA4GA1UdDwEB/wQEAwIBhjANBgkqhkiG9w0BAQsF
AAOCAgEAALIY1wkilt/urfEVM5vKzr6utOeDWCUczmWX/RX4ljpRdgF+5fAIS4vH
tmXkqpSCOVeWUrJV9QvZn6L227ZwuE15cWi8DCDal3Ue90WgAJJZMfTshN4OI8cq
W9E4EG9wglbEtMnObHlms8F3CHmrw3k6KmUkWGoa+/ENmcVl68u/cMRl1JbW2bM+
/3A+SAg2c6iPDlehczKx2oa95QW0SkPPWGuNA/CE8CpyANIhu9XFrj3RQ3EqeRcS
AQQod1RNuHpfETLU/A2gMmvn/w/sx7TB3W5BPs6rprOA37tutPq9u6FTZOcG1Oqj
C/B7yTqgI7rbyvox7DEXoX7rIiEqyNNUguTk/u3SZ4VXE2kmxdmSh3TQvybfbnXV
4JbCZVaqiZraqc7oZMnRoWrXRG3ztbnbes/9qhRGI7PqXqeKJBztxRTEVj8ONs1d
WN5szTwaPIvhkhO3CO5ErU2rVdUr89wKpNXbBODFKRtgxUT70YpmJ46VVaqdAhOZ
D9EUUn4YaeLaS8AjSF/h7UkjOibNc4qVDiPP+rkehFWM66PVnP1Msh93tc+taIfC
EYVMxjh8zNbFuoc7fzvvrFILLe7ifvEIUqSVIC/AzplM/Jxw7buXFeGP1qVCBEHq
391d/9RAfaZ12zkwFsl+IKwE/OZxW8AHa9i1p4GO0YSNuczzEm4=
-----END CERTIFICATE-----
-----BEGIN CERTIFICATE-----
MIIHQjCCBSqgAwIBAgICEAIwDQYJKoZIhvcNAQELBQAwcDELMAkGA1UEBhMCUlUx
PzA9BgNVBAoMNlRoZSBNaW5pc3RyeSBvZiBEaWdpdGFsIERldmVsb3BtZW50IGFu
ZCBDb21tdW5pY2F0aW9uczEgMB4GA1UEAwwXUnVzc2lhbiBUcnVzdGVkIFJvb3Qg
Q0EwHhcNMjIwMzAyMTEyNTE5WhcNMjcwMzA2MTEyNTE5WjBvMQswCQYDVQQGEwJS
VTE/MD0GA1UECgw2VGhlIE1pbmlzdHJ5IG9mIERpZ2l0YWwgRGV2ZWxvcG1lbnQg
YW5kIENvbW11bmljYXRpb25zMR8wHQYDVQQDDBZSdXNzaWFuIFRydXN0ZWQgU3Vi
IENBMIICIjANBgkqhkiG9w0BAQEFAAOCAg8AMIICCgKCAgEA9YPqBKOk19NFymrE
wehzrhBEgT2atLezpduB24mQ7CiOa/HVpFCDRZzdxqlh8drku408/tTmWzlNH/br
HuQhZ/miWKOf35lpKzjyBd6TPM23uAfJvEOQ2/dnKGGJbsUo1/udKSvxQwVHpVv3
S80OlluKfhWPDEXQpgyFqIzPoxIQTLZ0deirZwMVHarZ5u8HqHetRuAtmO2ZDGQn
vVOJYAjls+Hiueq7Lj7Oce7CQsTwVZeP+XQx28PAaEZ3y6sQEt6rL06ddpSdoTMp
BnCqTbxW+eWMyjkIn6t9GBtUV45yB1EkHNnj2Ex4GwCiN9T84QQjKSr+8f0psGrZ
vPbCbQAwNFJjisLixnjlGPLKa5vOmNwIh/LAyUW5DjpkCx004LPDuqPpFsKXNKpa
L2Dm6uc0x4Jo5m+gUTVORB6hOSzWnWDj2GWfomLzzyjG81DRGFBpco/O93zecsIN
3SL2Ysjpq1zdoS01CMYxie//9zWvYwzI25/OZigtnpCIrcd2j1Y6dMUFQAzAtHE+
qsXflSL8HIS+IJEFIQobLlYhHkoE3avgNx5jlu+OLYe0dF0Ykx1PGNjbwqvTX37R
Cn32NMjlotW2QcGEZhDKj+3urZizp5xdTPZitA+aEjZM/Ni71VOdiOP0igbw6asZ
2fxdozZ1TnSSYNYvNATwthNmZysCAwEAAaOCAeUwggHhMBIGA1UdEwEB/wQIMAYB
Af8CAQAwDgYDVR0PAQH/BAQDAgGGMB0GA1UdDgQWBBTR4XENCy2BTm6KSo9MI7NM
XqtpCzAfBgNVHSMEGDAWgBTh0YHlzlpfBKrS6badZrHF+qwshzCBxwYIKwYBBQUH
AQEEgbowgbcwOwYIKwYBBQUHMAKGL2h0dHA6Ly9yb3N0ZWxlY29tLnJ1L2NkcC9y
b290Y2Ffc3NsX3JzYTIwMjIuY3J0MDsGCCsGAQUFBzAChi9odHRwOi8vY29tcGFu
eS5ydC5ydS9jZHAvcm9vdGNhX3NzbF9yc2EyMDIyLmNydDA7BggrBgEFBQcwAoYv
aHR0cDovL3JlZXN0ci1wa2kucnUvY2RwL3Jvb3RjYV9zc2xfcnNhMjAyMi5jcnQw
gbAGA1UdHwSBqDCBpTA1oDOgMYYvaHR0cDovL3Jvc3RlbGVjb20ucnUvY2RwL3Jv
b3RjYV9zc2xfcnNhMjAyMi5jcmwwNaAzoDGGL2h0dHA6Ly9jb21wYW55LnJ0LnJ1
L2NkcC9yb290Y2Ffc3NsX3JzYTIwMjIuY3JsMDWgM6Axhi9odHRwOi8vcmVlc3Ry
LXBraS5ydS9jZHAvcm9vdGNhX3NzbF9yc2EyMDIyLmNybDANBgkqhkiG9w0BAQsF
AAOCAgEARBVzZls79AdiSCpar15dA5Hr/rrT4WbrOfzlpI+xrLeRPrUG6eUWIW4v
Sui1yx3iqGLCjPcKb+HOTwoRMbI6ytP/ndp3TlYua2advYBEhSvjs+4vDZNwXr/D
anbwIWdurZmViQRBDFebpkvnIvru/RpWud/5r624Wp8voZMRtj/cm6aI9LtvBfT9
cfzhOaexI/99c14dyiuk1+6QhdwKaCRTc1mdfNQmnfWNRbfWhWBlK3h4GGE9JK33
Gk8ZS8DMrkdAh0xby4xAQ/mSWAfWrBmfzlOqGyoB1U47WTOeqNbWkkoAP2ys94+s
Jg4NTkiDVtXRF6nr6fYi0bSOvOFg0IQrMXO2Y8gyg9ARdPJwKtvWX8VPADCYMiWH
h4n8bZokIrImVKLDQKHY4jCsND2HHdJfnrdL2YJw1qFskNO4cSNmZydw0Wkgjv9k
F+KxqrDKlB8MZu2Hclph6v/CZ0fQ9YuE8/lsHZ0Qc2HyiSMnvjgK5fDc3TD4fa8F
E8gMNurM+kV8PT8LNIM+4Zs+LKEV8nqRWBaxkIVJGekkVKO8xDBOG/aN62AZKHOe
GcyIdu7yNMMRihGVZCYr8rYiJoKiOzDqOkPkLOPdhtVlgnhowzHDxMHND/E2WA5p
ZHuNM/m0TXt2wTTPL7JH2YC0gPz/BvvSzjksgzU5rLbRyUKQkgU=
-----END CERTIFICATE-----
"""

try:
    _CA_PATH = Path(__file__).resolve().parent / "ru-ca.pem"
    _pem = RU_CA_PEM
    for _cand in ("/etc/ssl/certs/ca-certificates.crt", "/etc/ssl/cert.pem", "/etc/pki/tls/certs/ca-bundle.crt"):
        try:
            if os.path.exists(_cand):
                _sys = Path(_cand).read_text(encoding="utf-8", errors="replace").rstrip()
                if "BEGIN CERTIFICATE" in _sys:
                    _pem = _sys + "\n" + _pem
                break
        except Exception:
            pass
    _CA_PATH.write_text(_pem)
    VERIFY = str(_CA_PATH)
except Exception:
    VERIFY = True

SESSION = requests.Session()
SESSION.verify = VERIFY
SESSION.headers["Authorization"] = MAX_TOKEN

_CACHE = Path(__file__).resolve().parent / "scenario.json"

def fetch_scenario():
    """Скачивает scenario.json с Яндекс Диска; при сбое — использует локальную копию."""
    base = "https://cloud-api.yandex.net/v1/disk/public/resources"
    wanted = SCENARIO_PATH.lstrip("/")
    hrefs = []
    for p in ("/scenario.json", "scenario.json"):
        try:
            r = SESSION.get(base + "/download", params={"public_key": DISK_PUBLIC_KEY, "path": p}, timeout=20)
            if r.status_code == 200 and r.json().get("href"):
                hrefs.append(r.json()["href"])
        except Exception as e:
            print(f"[scenario] path={p}: {e}")
    try:
        r = SESSION.get(base, params={"public_key": DISK_PUBLIC_KEY, "limit": 100}, timeout=20)
        for it in (r.json().get("_embedded") or {}).get("items", []):
            if it.get("name") == wanted and it.get("file"):
                hrefs.append(it["file"])
    except Exception as e:
        print(f"[scenario] список папки: {e}")

    last_err = "ссылки не получены"
    for attempt in range(3):
        for href in hrefs:
            try:
                data = requests.get(href, timeout=60, verify=VERIFY).content
                parsed = json.loads(data)  # проверка валидности
                try:
                    _CACHE.write_bytes(data)
                except Exception:
                    pass
                return parsed
            except Exception as e:
                last_err = e
                time.sleep(2)
    if _CACHE.exists():
        print("[scenario] используем локальную копию")
        return json.loads(_CACHE.read_text(encoding="utf-8"))
    raise RuntimeError(f"Сценарий недоступен: {last_err}")

_scen = fetch_scenario()
IMAGES = _scen["images"]
STEPS = {int(k): v for k, v in _scen["steps"].items()}
FINISH_TEXT = _scen.get("finish_text", "Вечер завершён 💛")

STEP_FINISH = -1
STATE = {}

def send(user_id=None, chat_id=None, text="", attachments=None):
    params = {}
    if user_id is not None:
        params["user_id"] = user_id
    elif chat_id is not None:
        params["chat_id"] = chat_id
    body = {"text": text or ""}
    if attachments:
        body["attachments"] = attachments
    if TEST_MODE:
        imgs = [a["payload"]["url"][:40] for a in (attachments or []) if a["type"] == "image"]
        btns = [b["text"] for a in (attachments or []) if a["type"] == "inline_keyboard"
                for b in a["payload"]["buttons"][0]]
        print(f"[SEND] images={imgs} buttons={btns} text_len={len(text or '')} head={(text or '')[:70]!r}")
        return {"ok": True}
    if not MAX_TOKEN:
        print("[MAX] MAX_BOT_TOKEN не задан в переменных окружения!")
        return {}
    r = SESSION.post(f"{MAX_API}/messages", params=params, json=body, timeout=30)
    if r.status_code >= 400:
        print("[MAX] error", r.status_code, r.text[:300])
        return {}
    return r.json()

def keyboard(label, payload):
    return {"type": "inline_keyboard",
            "payload": {"buttons": [[{"type": "callback", "text": label, "payload": payload}]]}}

def img(key):
    return {"type": "image", "payload": {"url": IMAGES[key]}}

def send_step(user_id, chat_id, step_id):
    st = STEPS[step_id]
    att = [img(k) for k in st.get("images", [])]
    if st.get("button"):
        nxt = st["next"]
        att.append(keyboard(st["button"], "finish" if nxt is None else f"s{nxt}"))
    send(user_id=user_id, chat_id=chat_id, text=st["text"], attachments=att or None)

def next_step(user_id, step_id):
    STATE[user_id] = {"pos": step_id, "t": time.time()}

def current(user_id):
    if user_id in STATE and STATE[user_id]["pos"] != STEP_FINISH:
        return STATE[user_id]["pos"]
    return None

def answer(callback_id, notification="…"):
    """Отвечает серверу MAX на нажатие callback-кнопки (чтобы кнопка не «крутилась»)."""
    if not callback_id:
        return
    if TEST_MODE:
        print(f"[ANSWER] callback_id={callback_id} notification={notification!r}")
        return
    if not MAX_TOKEN:
        return
    try:
        r = SESSION.post(f"{MAX_API}/answers", params={"callback_id": callback_id},
                         json={"notification": notification}, timeout=15)
        if r.status_code >= 400:
            print("[MAX] answers error", r.status_code, r.text[:200])
    except Exception as e:
        print("[MAX] answers exception:", e)

def extract_ids(data):
    uid = cid = text = payload = None
    cb = data.get("callback") or {}
    if isinstance(cb, dict):
        payload = cb.get("payload")
        msg = cb.get("message") or {}
        if isinstance(msg, dict):
            rec = msg.get("recipient") or {}
            if isinstance(rec, dict):
                cid = rec.get("chat_id")
            sender = msg.get("sender") or {}
            if isinstance(sender, dict):
                uid = sender.get("user_id")
        u = cb.get("user") or {}
        if isinstance(u, dict) and uid is None:
            uid = u.get("user_id")
    msg = data.get("message") or {}
    if isinstance(msg, dict):
        sender = msg.get("sender") or {}
        if isinstance(sender, dict) and uid is None:
            uid = sender.get("user_id")
        rec = msg.get("recipient") or {}
        if isinstance(rec, dict) and cid is None:
            cid = rec.get("chat_id")
        body = msg.get("body") or {}
        if isinstance(body, dict):
            text = (body.get("text") or "").strip()
    uid = uid if uid is not None else data.get("user_id")
    cid = cid if cid is not None else data.get("chat_id")
    return uid, cid, text, payload

def process_update(data):
    if not isinstance(data, dict):
        return
    uid, cid, text, payload = extract_ids(data)
    if uid is None and cid is None:
        return
    ut = data.get("update_type")

    if ut == "bot_started":
        pos = current(uid)
        if pos is None:
            next_step(uid, 0); send_step(uid, cid, 0)
        else:
            send_step(uid, cid, pos)
        return

    if ut == "message_callback":
        cbid = (data.get("callback") or {}).get("callback_id")
        answer(cbid)
        if payload == "finish":
            STATE[uid] = {"pos": STEP_FINISH, "t": time.time()}
            send(user_id=uid, chat_id=cid, text=FINISH_TEXT)
        elif isinstance(payload, str) and payload.startswith("s"):
            try:
                n = int(payload[1:])
            except ValueError:
                return
            if n in STEPS:
                next_step(uid, n)
                send_step(uid, cid, n)
        return

    if ut == "message_created":
        pos = current(uid)
        if pos is None:
            next_step(uid, 0); send_step(uid, cid, 0)
            return
        if text.startswith("/"):
            low = text.lower()
            if low in ("/start", "/начать", "/repeat", "/повтор"):
                send_step(uid, cid, pos)
            elif low == "/help":
                send(user_id=uid, chat_id=cid,
                     text="Команды бота:\n/start — продолжить курс с текущего шага\n/help — помощь")
            else:
                send(user_id=uid, chat_id=cid,
                     text="Я — ваш проводник по курсу «12 вечеров». Нажмите кнопку под последним сообщением, чтобы продолжить. Хотите вернуться к текущему шагу — напишите /start.")
        return

app = Flask(__name__)

@app.route("/", methods=["GET"])
@app.route("/health", methods=["GET"])
def health():
    return jsonify(ok=True, bot="language-of-closeness")

@app.route("/", methods=["POST"])
@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(force=True, silent=True) or {}
    try:
        print("[UPDATE]", json.dumps(data, ensure_ascii=False)[:600])
        process_update(data)
    except Exception:
        traceback.print_exc()
    return jsonify(ok=True), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
