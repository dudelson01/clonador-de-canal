#!/usr/bin/env python3
"""Junta varias saidas do achar_subnicho.py num json so. Uso: juntar_varreduras.py saida.json a.json b.json ..."""
import json, sys
tot = {"buscas": {}, "canais": {}}
for f in sys.argv[2:]:
    d = json.load(open(f))
    tot["buscas"].update(d["buscas"])
    for cid, c in d["canais"].items():
        t = tot["canais"].setdefault(cid, {"nome": c["nome"], "grupos": [], "buscas": [], "achados": {}})
        for k in ("grupos", "buscas"):
            t[k] += [x for x in c[k] if x not in t[k]]
        t["achados"].update(c["achados"])
        for k, v in c.items():
            if k not in ("grupos", "buscas", "achados") and (k not in t or t[k] is None): t[k] = v
json.dump(tot, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
print(len(tot["buscas"]), "buscas,", len(tot["canais"]), "canais")
