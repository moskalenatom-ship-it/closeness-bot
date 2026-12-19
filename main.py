# -*- coding: utf-8 -*-
"""
Бот курса «Язык близости: 12 вечеров» — MAX Bot API (бот se1000009342_bot).
Файлы: main.py, requirements.txt (flask, requests)
Запуск: python main.py   (порт берётся из переменной окружения PORT, по умолчанию 8080)
"""
import json, os, time, traceback
from pathlib import Path
import requests
from flask import Flask, request, jsonify

MAX_API = "https://platform-api2.max.ru"
MAX_TOKEN = os.environ.get("MAX_BOT_TOKEN", "").strip()   # токен задаётся переменной окружения на хостинге
MAX_SECRET = os.environ.get("MAX_SECRET", "ybliz-2026-secret-8Km3pQ7Z").strip()
TEST_MODE = os.environ.get("TEST_MODE") == "1"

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
    _CA_PATH.write_text(RU_CA_PEM)
    VERIFY = str(_CA_PATH)
except Exception:
    VERIFY = True

SESSION = requests.Session()
SESSION.verify = VERIFY
SESSION.headers["Authorization"] = MAX_TOKEN

IMAGES = {
  "evening-01-preview": "https://iu.oneme.ru/uploadImage?r=Al7p8WiMnXADBgmnKBv_6nv70f82K00yMhEhNlsYHs8MHDl1NRsGDZHV68zj8IOJl9tK1cXweAKuIWbBobtFx6yvZFpsQZ-Jtdau3drC4K-Ytp0cq3S9-7BpYLqbAuk",
  "evening-01-q1": "https://iu.oneme.ru/uploadImage?r=Al7p8WiMnXADBgmnKBtFIIG7SC39Lec8xlQJIBzu5i887VCAHQnNsyucO2l-17JbadKdl1_5e5kNB7eAet_pSqVmVehP6mkfXJTp4_8Nm_ADuADJx9_VobFudKTMWJo",
  "evening-01-q2": "https://iu.oneme.ru/uploadImage?r=Al7p8WiMnXADBgmnKBuWuJgeDPAXSSQR3fUWQLU5J8bP0R5OWvvwGnOhpyfz1cBl430QKAab1Mcy3I54DPW6iW7Z0wu0PbVH4cvIAIT4IrFP34VpPNwl_LY6F02BNPU",
  "evening-01-q3": "https://iu.oneme.ru/uploadImage?r=Al7p8WiMnXADBgmnKBvqTeunKQ2LQyyvPXVQgKgeV382fYUU9ccV3QLsCZMJ6U-gxnT4KWySeOG3Stz81hkfgFAOvIeXwohUOvdF3c__YFyyigNgoLA8qBrW-AIeK0Y",
  "evening-01-q4": "https://iu.oneme.ru/uploadImage?r=Al7p8WiMnXADBgmnKBujxkvLNU1D8d_mbis8a0RKnH-iXVdOBZVQ_Jyb1JWuXiUpLRDj1e6K-NsvmuaUY5xSY3O7RzI6WclM9vYJyoMM1LZguu8ak7CdXwKHOBxYblc",
  "evening-01-q5": "https://iu.oneme.ru/uploadImage?r=Al7p8WiMnXADBgmnKBvzYvvMpl_pBcHRY4yapv2B589ct6i8wI2GVXz4BR4WozEDEzdywbsUWASH_Pcr4-OcO4x1gH1Kf45sNeAxKy7AsZOovPhRg8hZtEjdgZsAP2M",
  "evening-01-q6": "https://iu.oneme.ru/uploadImage?r=Al7p8WiMnXADBgmnKBvCVqK0lv_aM-liSEHbJPe0u-e8j1Y-m6k5ZtwqM0Tt0jYsmCswy-hPUMRMwBRPTB8YY1pDLupo1FLk6jj4pvEkvxURsBVKMuV4U0yd5wuCkPg",
  "evening-01-reminder": "https://iu.oneme.ru/uploadImage?r=Al7p8WiMnXADBgmnKBvBtvt6mThGq5yXvnzcVE3n_F0HK1aifhDShWmoDD_Q9yYuhGQArT106BC2Ti1H7cmn6fAVkXEKtkR22quW2BpmbbpsjZDyRjS94K8COHykebA",
  "evening-01-practice-1": "https://iu.oneme.ru/uploadImage?r=Al7p8WiMnXADBgmnKBvU7OUFRQpnHYF7Y1Wna-Ty22Xlp4azFec-gJzRLapv_RwbOiSLoZKwqyDmwr-IxOBb0EVcfGnlolIi61C5Zhxdro7dg0DqHWnZk6IeVtXClwQ",
  "evening-01-practice-2": "https://iu.oneme.ru/uploadImage?r=Al7p8WiMnXADBgmnKBux-4VL1WyAdYslL1x47jf2yRHU81kJOGLpHsuFeGcdErQ_gEYJ5M4aWNx4HkABk98qft6yW1nqsXxPKA-U9H--493F3gx2JNOg9z3V1MmZ6iA",
  "evening-01-final": "https://iu.oneme.ru/uploadImage?r=Al7p8WiMnXADBgmnKBtABzW-exLsgbAmHXnJ6hnFzdQtdD-MA7ql_plrqE5O3gwT2unex4d2mNECEBSkEwAsWhXj3NEcbyoFapXUkEKd3GVaTe-f0NYp1vkeqLtraiA"
}

STEPS = {
 "0": {
  "text": "Здравствуйте! Я так рада вас видеть. Спасибо, что доверились мне и выбрали этот набор.\n\nНо главное — спасибо, что вы вообще решили уделить время вашим отношениям. Сам факт того, что вы здесь, уже говорит о том, как сильно вы друг друга цените и как хотите быть счастливее.\n\nМеня часто спрашивают, как правильно назвать то, что вы держите в руках. Это игра? Это тренинг? Я называю это «Семейная терапия в карточках».\n\nПочему так? Потому что здесь есть глубина, структура и бережность настоящей терапии, но без кабинетов, расписаний и страха. Это ваш личный семейный психолог, который всегда под рукой, в самое удобное для вас время.\n\nКак этим пользоваться? Всё просто. У вас есть 12 вечеров. Это 12 часов чистого, качественного времени вдвоем. Вы можете проходить их каждый день, можете раз в неделю по пятницам, а можете растянуть на несколько месяцев. Здесь нет жестких дедлайнов и оценок. Выбирайте тот ритм, который комфортен именно вам.\n\nНо есть несколько очень важных правил, от которых зависит, сработает это или нет.\n\nПервое. Отвечайте на вопросы искренне. Не так, как «надо» или как «правильно». А так, как чувствуете на самом деле. Здесь нет правильных и неправильных ответов. Есть только ваши настоящие чувства и мысли.\n\nВторое. Относитесь бережно к ответам друг друга. То, что вам скажет партнер, — это его правда. Даже если она отличается от вашей. Даже если она вас удивит или заденет. Ваша задача — не спорить и не переубеждать. Ваша задача — услышать.\n\nТретье. Помните, что важнее не сами вопросы. Важнее то пространство, которое вы создаете, когда садитесь друг напротив друга. Это пространство доверия, тишины, принятия. Оно ценнее любой правильности.\n\nИ четвертое. Если какая-то карточка причиняет боль, вызывает сильный дискомфорт — отложите её. Не надо себя мучить или заставлять. Скажите друг другу: «Давайте вернемся к этому позже». Или просто пропустите. Вы не на экзамене. Вы рядом с любимым человеком.\n\nИ еще одна очень важная вещь. Пожалуйста, обязательно делайте те маленькие практики, которыми заканчивается каждый вечер. Именно эти практики позволяют вам не просто поговорить, а сделать настоящий рывок — в сторону долгих, здоровых, наполненных и гармоничных отношений. Разговоры дают понимание. А практики дают опыт. А опыт — это то, что меняет нас по-настоящему.\n\nЕсть только одно условие, чтобы это сработало. Нужен правильный настрой. Желание услышать друг друга. Желание сделать шаг навстречу. Желание развивать вашу любовь. Если вы садитесь за эти карточки с открытым сердцем — магия начнется сама собой.\n\nЖелаю вам невероятных открытий друг о друге. Начинайте, когда будете готовы. Я мысленно с вами! 💛",
  "images": [],
  "button": "Начать путь",
  "next": 1
 },
 "1": {
  "text": "Добро пожаловать в ваше личное пространство близости.\n\nЕсли вы открыли этот файл, значит, вам обоим хочется большего. Не просто удобного быта, не просто «соседства по ипотеке» и совместного воспитания детей. Хочется снова почувствовать то тепло, от которого вырастают крылья.\n\nЗа один только день мы успеваем побывать в десятке ролей. Утром — повар у плиты. Потом — водитель: развести всех по кружкам и делам. Потом — работник: заработать деньги. Потом — спасатель: вытереть слёзы, поддержать, решить. Потом — аниматор: развлечь и занять детей. Потом — снова уборка, дела, списки. И так весь день. А на роли мужа и жены времени не остаётся.\n\nИ всё реже мы говорим о том, что на самом деле важно: о том, что любим, о чём мечтаем, что нас радует и тревожит. Мы говорим на языке фактов — и всё реже на языке чувств и любви.\n\nПри этом большинство пар боится «выяснять отношения». Кажется: если я скажу о том, что для меня важно, — начнётся выяснение, ссора, скандал. Поэтому то, что нужно проговорить, мы замалчиваем. Обиды копятся месяцами — и однажды выходят наружу язвительными репликами, претензиями, наездами. Уже не по делу, а по накопленному.\n\nНо вот в чём правда: все пары ссорятся, и это нормально. Секрет не в том, чтобы не ссориться никогда, а в умении решать конфликты спокойно — это самый важный навык, на котором держится любая пара.\n\nИ эти 12 вечеров — не про то, чтобы исправить партнёра или разобрать ваши ошибки. Это пространство, где вы оставляете все роли за порогом. Где не нужно быть правильными, сильными и удобными. Где можно быть собой — искренним, нежным, смешным, весёлым, живым. Настоящим.\n\nПеред вами 12 вечеров. Один вечер — одна тема.\n\nНе торопитесь и не спешите отвечать быстро. Просто будьте искренними. Слушайте друг друга: смейтесь, если хочется, молчите, если нужно. Не пытайтесь охватить всё сразу — всё просто: вечер за вечером, через откровенные разговоры вы вдумчиво простраиваете свою близость.\n\nИ помните: любовь — это не картина на стене, а живой тёплый огонь. А эти 12 вечеров — ваши дрова. Они позволят вашему огню гореть всегда.",
  "images": [],
  "button": "Дальше",
  "next": 2
 },
 "2": {
  "text": "⚙ Как пользоваться\n\nВыделите время. Договоритесь заранее о конкретном дне и времени — и запишите их. Так вечер точно случится, а не отложится «на потом». Вам нужен один час только для вас двоих: тишина, никаких отвлечений.\n\nФормат. В каждом вечере — 6 вопросов и одна небольшая практика. Читайте вопросы по очереди. Дайте каждому высказаться полностью, не перебивая и не оценивая.\n\nМожно не всё. Не успели обсудить какой-то вопрос или он сейчас не откликается? Это нормально. Перенесите на следующий раз или выберите только то, что актуально сегодня. Здесь нет обязательной программы.\n\nСделайте практику. Она переводит разговор из головы в реальные тёплые действия. Слова забываются, а действия становятся привычкой — поэтому практика и есть ваш якорь вечера.\n\nВозвращайтесь. Эти вечера не одноразовые. Через полгода те же вопросы откроются с новой стороны: вы изменитесь, и ответы изменятся тоже. Приходите сюда снова.\n\n🍷 Атмосфера\n\nПодготовьте всё заранее. Листы бумаги, ручки, блокнот — всё, что понадобится для практик, пусть будет рядом. И маленький ритуал начала: обнимитесь перед первым вопросом. С этого объятия вы уже не «дела и заботы» — вы снова вы двое.\n\nЗамедлитесь. Заварите вкусный чай, откройте бутылку вина или просто налейте воды.\n\nСмените картинку. Зажгите свечи, приглушите верхний свет. Сходите в тихое кафе, выберитесь в парк или просто переберитесь с дивана на пол, укутавшись в пледы.\n\nОградите себя. Телефоны — экранами вниз. Если есть дети: отправьте к бабушке, включите мультики или честно скажите: «Мама и папа будут заняты 40 минут. Мы вас очень любим, но сейчас нам нужно побыть вдвоём».",
  "images": [],
  "button": "Дальше",
  "next": 3
 },
 "3": {
  "text": "🛡 Шесть правил наших вечеров\n\n1. Говорите искренне и только про себя.\nНе про то, какой партнёр плохой, а про то, что происходит именно с вами. Формула простая: «Когда происходит вот это — я чувствую вот это — мне хочется вот этого».\n❌ «Ты вечно сидишь в телефоне!»\n✅ «Когда ты смотришь в экран, пока я говорю, мне одиноко. Я хочу, чтобы мы просто десять минут побыли вместе».\n\n2. Слушайте, чтобы понять, а не чтобы возразить.\nПока партнёр говорит, не готовьте в голове ответный удар. Когда он закончит, сначала отразите его слова: «Правильно ли я понял, что ты чувствуешь…?» Убедитесь, что услышали именно то, что он хотел донести. И только потом говорите своё.\n\n3. У вас есть стоп-слово.\nЕсли вопрос оказался слишком острым или вы чувствуете, что закипаете, — разговор нужно остановить. Заранее договоритесь о слове, которое вы никогда не используете в быту. Например, «Огурец». Кто-то сказал «Огурец!» — обсуждение мгновенно прекращается. Без обид, без давления, без «ну давай договорим». Вернётесь к теме позже, когда оба будете готовы.\n\n4. Договаривайтесь, а не просто обсуждайте.\nРазговор — только половина пути. Если вы услышали два разных мнения по важному вопросу, не оставляйте их висеть в воздухе. Пройдите четыре шага из «Правила договорённости» — они придут в следующем сообщении.\n\n5. Один говорит — другой благодарит.\nОтвечаем строго по очереди. Когда говорящий закончил, слушающий обязательно говорит: «Спасибо, что поделился со мной» или «Я тебя услышал». И только потом вы меняетесь ролями. Это создаёт то самое чувство безопасности, ради которого всё и затевается.\n\n6. Практика вечера — это то, что делает вас ближе.\nПрактика в конце вечера — не домашняя работа и не галочка в списках. Всё, что вы обсуждаете за вечерами, — пока только разговор. А наша задача — чтобы вы научились по-другому выстраивать контакт друг с другом: поэтому каждая практика — это маленький шаг, который переводит разговор в тёплое, живое действие. Делайте их понемногу, бережно, без спешки — так разговор о близости постепенно станет привычкой общаться аккуратно, тактично и тепло.",
  "images": [],
  "button": "Дальше",
  "next": 4
 },
 "4": {
  "text": "🤝 Правило договорённости: что делать, если ваши ответы не совпали\n\n«Спасибо, что поделился» — это не точка. Это запятая. Разговор — только половина пути; вторая половина — решение, которое устраивает обоих. Если после важного для вас обоих вопроса вы услышали два разных мнения — не оставляйте их висеть в воздухе: иначе они могут вас разрушить. Дальше вам нужно самостоятельно пройти четыре шага.\n\nШаг 1. Спуститесь от «хочу» к «зачем».\nЗа каждым «хочу» стоит что-то большее: потребность и страх. Поэтому не спорьте пока о самом желании. Каждый отвечает на два вопроса: «Что мне даёт моё желание? Чего я боюсь, если его не будет?»\n\nПример:\n— «Хочу, чтобы выходные мы проводили только вдвоём. Это даёт мне ощущение, что мы снова муж и жена, а не только родители. Я боюсь, что мы отдаляемся».\n— «А я хочу раз в месяц встречаться с друзьями. Это даёт мне свободу и дыхание. Я боюсь, что вся моя жизнь замкнётся на доме и семье».\n\nТеперь вы спорите не «он хочет — она не хочет». Вы видите две настоящие потребности: потребность в близости — и потребность в своём пространстве. И обе — настоящие.\n\nШаг 2. Признайте обе потребности настоящими.\nСкажите вслух: «Твоя потребность важна. И моя важна. Мы не враги — мы просто хотим разных способов чувствовать себя в безопасности».\n\nШаг 3. Найдите третий вариант.\nВместе придумайте три решения, которые закрывают обе потребности. Не «половину каждому», а то, что даёт обоим то, что им нужно. Главное правило мозгового штурма: пока придумываем — не критикуем.\n\nПример — как могла бы договориться наша пара:\n— Вариант 1: «Суббота — только вдвоём, полностью. А в воскресенье каждый занимается своим: кто-то с друзьями, кто-то со своей книгой».\n— Вариант 2: «Один вечер выходных — наше свидание. А раз в месяц зовём друзей вместе: близость и общение в одном вечере».\n— Вариант 3: «Чередуем недели: одну проводим вдвоём целиком, следующую делаем свободной — каждый планирует её сам».\n\nВсе три варианта закрывают обе потребности — и близость, и личное пространство. Осталось только выбрать свой.\n\nШаг 4. Возьмите тест-драйв.\nВыберите один вариант и договоритесь попробовать его две недели. Через две недели вернитесь и спросите: «Работает? Что подкрутить?» Договорённость — не приговор, а эксперимент.\n\nЕсли третий вариант не нашёлся сегодня — это нормально. Назначьте конкретный день, когда вернётесь к теме, и до тех пор уважайте границу каждого. Отношения важнее победы в споре.",
  "images": [],
  "button": "Дальше",
  "next": 5
 },
 "5": {
  "text": "🗓 Карта 12 вечеров\n\n1. Мы из прошлого\n2. Наша суперсила как пары\n3. Здоровые мы\n4. Быт и организация жизни\n5. Разговор по душам\n6. Коммуникация: искусство быть услышанным\n7. Мы и наше окружение\n8. Личное пространство и границы: я и мы\n9. Табу и секреты: возвращаем доверие\n10. Финансы и деньги в паре\n11. Интимность и близость: доверие телом\n12. Мы из будущего\n\n📄 Ваша шпаргалка экологичного общения\n\nПодготовьте лист бумаги — обычный, красивый, любой. Это будет ваша шпаргалка: на неё вы будете выписывать фразы, которые помогают говорить о трудном без ссоры. С этого дня она станет вашим помощником в конфликтных точках: когда слова застревают в горле или, наоборот, готовы вылететь слишком резко, вы просто заглянете на лист и возьмёте оттуда готовую фразу.\n\nКаждый новый вечер будет добавлять на эту шпаргалку что-то своё. К концу курса на листе соберётся ваш личный набор фраз, которые работают именно в вашей паре.\n\nПовесьте шпаргалку на видное место: на холодильник, на зеркало, на дверь. Она должна быть перед глазами — не в ящике стола и не в глубине заметок. Чтобы в любой момент, даже в середине трудного разговора, вы могли туда заглянуть и выбрать фразу вместо привычной защиты.\n\nИ ещё одно правило: раз в неделю, в спокойный момент, проговаривайте одну-две фразы со шпаргалки друг другу — просто так, без конфликта. Навык закрепляется, когда его тренируют в мирное время.\n\nПомните: за каждым раздражением, обидой или молчанием в вашей паре стоит страх потерять друг друга. Мы говорим не о проблемах — мы ищем, как быть ближе.",
  "images": [],
  "button": "Начать вечер 1",
  "next": 6
 },
 "6": {
  "text": "🌙 ВЕЧЕР №1: МЫ ИЗ ПРОШЛОГО\n\nТема сегодняшнего вечера — мы из прошлого.\n\nМы приходим в отношения не с пустыми руками. Каждый из нас несет в паре невидимый багаж: сценарии из детства, родительские уроки, старые страхи и мечты. А еще мы приносим ту самую искру, которая вспыхнула в самом начале, когда вы только смотрели друг на друга и не могли наговориться.\n\nЭтот вечер — не про копание в «грязном белье» и не про то, чтобы искать виноватых в нашем прошлом. Это путешествие к истокам.\n\nМы посмотрим на то, как нас учили любить в родительских семьях. Вспомним, с чего начиналась наша собственная история. И поймем, почему мы реагируем друг на друга именно так, а не иначе. Ведь чтобы построить крепкое будущее, нужно сначала честно встретиться со своим прошлым.",
  "images": [
   "evening-01-preview"
  ],
  "button": "Дальше",
  "next": 7
 },
 "7": {
  "text": "❓ Вопрос 1",
  "images": [
   "evening-01-q1"
  ],
  "button": "Дальше",
  "next": 8
 },
 "8": {
  "text": "❓ Вопрос 2",
  "images": [
   "evening-01-q2"
  ],
  "button": "Дальше",
  "next": 9
 },
 "9": {
  "text": "❓ Вопрос 3",
  "images": [
   "evening-01-q3"
  ],
  "button": "Дальше",
  "next": 10
 },
 "10": {
  "text": "❓ Вопрос 4",
  "images": [
   "evening-01-q4"
  ],
  "button": "Дальше",
  "next": 11
 },
 "11": {
  "text": "❓ Вопрос 5",
  "images": [
   "evening-01-q5"
  ],
  "button": "Дальше",
  "next": 12
 },
 "12": {
  "text": "❓ Вопрос 6",
  "images": [
   "evening-01-q6"
  ],
  "button": "Дальше",
  "next": 13
 },
 "13": {
  "text": "💡 Напоминание вечера — читайте вслух перед практикой.",
  "images": [
   "evening-01-reminder"
  ],
  "button": "Дальше",
  "next": 14
 },
 "14": {
  "text": "🎯 ПРАКТИКА ВЕЧЕРА: «НАША ПЕСНЯ»\n\nВспомните ту самую песню, которая прочно ассоциируется с началом ваших отношений, с самым началом вашей любви. Ту, про которую вы точно знаете: «Это про нас».\n\nВозможно, это песня, под которую вы танцевали свой первый медленный танец на дискотеке или свадьбе. Возможно, это мелодия, которая играла, когда вы смотрели вместе какой-то важный фильм и проживали сильные чувства.\n\nИли просто та, которую вы пели вместе в машине, гуляя или готовя ужин в те самые первые месяцы.\n\nНайдите эту песню в интернете или в своем плейлисте. Приглушите свет, встаньте лицом друг к другу, крепко обнимитесь и просто потанцуйте медленный танец под неё 2–3 минуты. Не нужно никаких сложных движений — просто покачайтесь в объятиях, закройте глаза, если хочется, и позвольте себе вернуться в те самые чувства, те самые надежды и ту самую нежность, которая была в самом начале. Танцуйте так, будто время остановилось и в этом мире существуют только вы двое.\n\nПосле танца подержите друг друга за руки пару секунд молча — просто так. А потом скажите вслух по одной фразе, которая начинается со слов: «Я рад(а), что тогда…». Вот с этого и начинается ваша история.",
  "images": [
   "evening-01-practice-1",
   "evening-01-practice-2"
  ],
  "button": "Дальше",
  "next": 15
 },
 "15": {
  "text": "🕊 ПОДВЕДЕНИЕ ИТОГОВ ВЕЧЕРА\n\nСегодня вы сделали большое и очень нежное дело.\n\nВы не просто вспомнили детство или первые свидания. Вы заглянули друг другу в корень. Увидели, откуда каждый из вас пришел, какие шрамы и какие мечты принесли в вашу пару.\n\nИ главное — вы приняли всё это друг в друге.\n\nТеперь вы знаете: за каждой вашей привычкой или реакцией стоит живая история. Вы увидели друг друга по-настоящему.\n\nВыдохните. Обнимитесь. Вы сегодня стали чуточку ближе.\n\n🌙 Ритуал вечера: завершите вечер объятием минимум на 20 секунд и словами: «Я здесь. Я с тобой».",
  "images": [
   "evening-01-final"
  ],
  "button": "Спасибо, до встречи",
  "next": None
 }
}
STEPS = {int(k): v for k, v in STEPS.items()}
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

def extract_ids(data):
    uid = cid = text = payload = None
    msg = data.get("message") or {}
    if isinstance(msg, dict):
        sender = msg.get("sender") or {}
        if isinstance(sender, dict):
            uid = sender.get("user_id")
        rec = msg.get("recipient") or {}
        if isinstance(rec, dict):
            cid = rec.get("chat_id")
        body = msg.get("body") or {}
        if isinstance(body, dict):
            text = (body.get("text") or "").strip()
    uid = uid if uid is not None else data.get("user_id")
    cid = cid if cid is not None else data.get("chat_id")
    cb = data.get("callback") or {}
    if isinstance(cb, dict):
        payload = cb.get("payload")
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
        if payload == "finish":
            STATE[uid] = {"pos": STEP_FINISH, "t": time.time()}
            send(user_id=uid, chat_id=cid,
                 text="Спасибо вам за этот вечер 💛\n\nВечер №1 «Мы из прошлого» завершён. Вы сделали важный шаг навстречу друг другу.\n\nНапоминание о вечере №2 «Наша суперсила как пары» придёт в оговорённый день. И помните: практики — ваш якорь. Я рядом.\n\nЕсли захотите пройти вечер заново — напишите /start.")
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
        process_update(data)
    except Exception:
        traceback.print_exc()
    return jsonify(ok=True), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
