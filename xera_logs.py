# -*- coding: utf-8 -*-
"""Xera o rexistro de accesos da web de reservas da rede de albergues (E7).

Unha liña por petición, separada por tabuladores:
  data_hora  ip  metodo  url  estado  bytes  tempo_ms  axente

Funciona con Python 2.7 (o do clúster) e con Python 3, e xera o mesmo
ficheiro nas dúas versións (usa o seu propio xerador pseudoaleatorio).

Uso:  python xera_logs.py --dias 30 --por-dia 40000 --saida logs.tsv
"""
from __future__ import print_function, division, unicode_literals
import argparse
import io
import sys
from datetime import datetime, timedelta


class Aleatorio(object):
    def __init__(self, semente):
        self.estado = semente

    def enteiro(self, minimo, maximo):
        self.estado = (self.estado * 6364136223846793005 + 1442695040888963407) % (2 ** 64)
        return minimo + (self.estado >> 33) % (maximo - minimo + 1)

    def real(self):
        return self.enteiro(0, 999999) / 1000000.0

    def escoller(self, lista):
        return lista[self.enteiro(0, len(lista) - 1)]


p = argparse.ArgumentParser()
p.add_argument("--dias", type=int, default=30)
p.add_argument("--por-dia", type=int, default=40000)
p.add_argument("--semente", type=int, default=7)
p.add_argument("--saida", default="logs.tsv")
a = p.parse_args()

r = Aleatorio(a.semente)
inicio = datetime(2027, 3, 1)
dia_caida = 17                 # un día con problemas no servidor: moitos erros 500
axentes = ["Mozilla/5.0 (Windows NT 10.0) Firefox/128.0", "Mozilla/5.0 (X11; Linux) Chrome/131.0",
           "Mozilla/5.0 (iPhone; iOS 18) Safari/605.1", "Mozilla/5.0 (Android 15) Chrome/131.0",
           "Googlebot/2.1", "bingbot/2.0"]
n = 0
with io.open(a.saida, "w", encoding="utf-8", newline="\n") as f:
    for d in range(a.dias):
        dia = inicio + timedelta(days=d)
        pasos = sorted(r.enteiro(0, 86399) for _ in range(a.por_dia))
        for s in pasos:
            t = dia + timedelta(seconds=s)
            x = r.real()
            if x < 0.25:
                metodo, url, bytes_ = "GET", "/", 18000
            elif x < 0.55:
                metodo, url, bytes_ = "GET", "/albergues/%d" % r.enteiro(1, 400), 24000
            elif x < 0.75:
                metodo, url, bytes_ = "GET", "/api/dispoñibilidade?albergue=%d" % r.enteiro(1, 400), 900
            elif x < 0.85:
                metodo, url, bytes_ = "GET", "/static/app.js", 120000
            elif x < 0.93:
                metodo, url, bytes_ = "POST", "/reservas", 600
            elif x < 0.97:
                metodo, url, bytes_ = "GET", "/camiños/%s" % r.escoller(["frances", "portugues", "norte", "primitivo", "ingles"]), 15000
            else:
                metodo, url, bytes_ = "GET", "/%s" % r.escoller(["wp-admin", "login.php", "albergues/9999", ".env"]), 300
            tempo = r.enteiro(20, 400)
            if url.startswith("/wp-admin") or url.endswith(".php") or url.endswith("9999") or url == "/.env":
                estado = 404
            elif d == dia_caida and 10 <= t.hour < 14 and r.real() < 0.6:
                estado, tempo = 500, r.enteiro(3000, 30000)
            elif r.real() < 0.004:
                estado = 500
            elif metodo == "GET" and url.startswith("/static") and r.real() < 0.5:
                estado, bytes_ = 304, 0
            else:
                estado = 200
            if estado >= 400:
                bytes_ = 300
            ip = "%d.%d.%d.%d" % (r.enteiro(1, 223), r.enteiro(0, 255), r.enteiro(0, 255), r.enteiro(1, 254))
            f.write(u"%s\t%s\t%s\t%s\t%d\t%d\t%d\t%s\n" % (t.strftime("%Y-%m-%d %H:%M:%S"), ip, metodo, url,
                                                           estado, bytes_ + r.enteiro(0, 999) if bytes_ else 0,
                                                           tempo, r.escoller(axentes)))
            n += 1
msx = "%s: %d peticións en %d días" % (a.saida, n, a.dias)
print(msx.encode("utf-8") if sys.version_info[0] < 3 else msx)
