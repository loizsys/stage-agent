#!/usr/bin/env python3
"""Coût de la vie : comparaison France / pays (donnees/cout-vie.json).

Commandes (pour l'agent) :
    python3 agent/coutvie.py manquants          pays du profil ou des candidatures sans fiche (ou fiche de plus de 6 mois)
    python3 agent/coutvie.py voir <pays>         affiche la fiche d'un pays (nom français, ex. « Suède »)
    python3 agent/coutvie.py ajouter <fichier>   ajoute ou remplace une fiche pays (JSON, format ci-dessous)

Format d'une fiche à ajouter :
{
  "pays": "Portugal",                      # nom français, comme dans l'application
  "numbeo": "Portugal",                    # nom du pays dans l'URL Numbeo
  "lien": "https://www.numbeo.com/cost-of-living/country_result.jsp?country=Portugal&displayCurrency=EUR",
  "prix": { <les 25 clés de CLES, en euros> },
  "notes": {"logement": ["…"], "nourriture": ["…"], "transport": ["…"], "quotidien": ["…"]}
}
"""
import datetime as dt
import json
import os
import sys
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import registre as R  # noqa: E402

import chemins as C  # noqa: E402

FICHIER = os.path.join(C.DONNEES, "cout-vie.json")
FICHIER_DEFAUT = os.path.join(C.MODELES, "cout-vie.json")   # fiches fournies avec le plugin
BUDGETS = os.path.join(C.DONNEES, "budget.json")
CLES = ["resto_pas_cher", "fastfood", "biere_bar", "cappuccino", "lait", "pain", "riz", "oeufs", "fromage", "poulet",
        "pommes", "bananes", "tomates", "pommes_de_terre", "ticket", "pass_mois", "essence", "charges_85m2",
        "forfait_mobile", "internet", "salle_sport", "cinema", "loyer_centre", "loyer_hors_centre", "salaire_net"]
THEMES = ["logement", "nourriture", "transport", "quotidien"]
_verrou = threading.Lock()  # les enregistrements de budget arrivent en parallèle depuis l'app
ALIAS = {"belgium": "Belgique", "ireland": "Irlande", "germany": "Allemagne", "switzerland": "Suisse", "netherlands": "Pays-Bas",
         "spain": "Espagne", "italy": "Italie", "portugal": "Portugal", "denmark": "Danemark", "sweden": "Suède",
         "finland": "Finlande", "norway": "Norvège", "united kingdom": "Royaume-Uni", "uk": "Royaume-Uni", "canada": "Canada",
         "luxembourg": "Luxembourg", "austria": "Autriche", "poland": "Pologne", "singapore": "Singapour",
         "malaysia": "Malaisie", "united states": "États-Unis", "usa": "États-Unis", "japan": "Japon",
         "australia": "Australie", "slovenia": "Slovénie", "slovakia": "Slovaquie", "thailand": "Thaïlande"}


def pays_fr(p):
    return ALIAS.get((p or "").strip().lower(), (p or "").strip())


def charger():
    """Fiches de l'élève ; à défaut, celles fournies avec le plugin."""
    for chemin in (FICHIER, FICHIER_DEFAUT):
        try:
            with open(chemin, encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, ValueError):
            continue
    return {"maj": None, "source": {}, "reference": "France", "pays": {}}


def _ecrire(chemin, d):
    tmp = f"{chemin}.{os.getpid()}.{threading.get_ident()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, chemin)


def valider_fiche(f):
    if not isinstance(f, dict) or not str(f.get("pays", "")).strip():
        raise ValueError("« pays » manquant")
    prix = f.get("prix") or {}
    manque = [k for k in CLES if not isinstance(prix.get(k), (int, float)) and prix.get(k) is not None]
    absent = [k for k in CLES if k not in prix]
    if manque or absent:
        raise ValueError(f"prix invalides ou absents : {manque + absent}")
    if not prix.get("loyer_hors_centre") or not prix.get("pass_mois"):
        raise ValueError("loyer_hors_centre et pass_mois sont indispensables")
    notes = f.get("notes") or {}
    if set(notes) - set(THEMES):
        raise ValueError(f"thèmes de notes autorisés : {THEMES}")
    for t, l in notes.items():
        if not isinstance(l, list) or not all(isinstance(x, str) and len(x) < 600 for x in l):
            raise ValueError(f"notes.{t} doit être une liste de phrases courtes")
    return {"numbeo": str(f.get("numbeo", "")), "lien": str(f.get("lien", "")), "maj": dt.date.today().isoformat(),
            "prix": {k: prix[k] for k in CLES}, "notes": {t: notes[t] for t in THEMES if t in notes}}


def ajouter(chemin):
    with open(chemin, encoding="utf-8") as fh:
        f = json.load(fh)
    fiche = valider_fiche(f)
    with _verrou, R.verrou():
        d = charger()
        d["pays"][pays_fr(f["pays"])] = fiche
        d["maj"] = dt.date.today().isoformat()
        _ecrire(FICHIER, d)
    print(f"Fiche « {pays_fr(f['pays'])} » enregistrée.")


def manquants():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import profil as P
    d = charger()
    voulus = list(dict.fromkeys([pays_fr(p) for p in P.charger().get("pays", [])] +
                                [pays_fr(c["pays"]) for c in R.charger() if c.get("statut") != "Rejetée"]))
    limite = (dt.date.today() - dt.timedelta(days=183)).isoformat()
    res = [p for p in voulus if p not in d["pays"] or (d["pays"][p].get("maj") or "") < limite]
    if "France" not in d["pays"] or (d["pays"]["France"].get("maj") or "") < limite:
        res.insert(0, "France")
    return res


# ---------------------------------------------------------------- réglages de budget (page Coût de la vie)

def budgets():
    try:
        with open(BUDGETS, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, ValueError):
        return {}


def sauver_budget(pays, reglages):
    if not isinstance(reglages, dict) or len(json.dumps(reglages)) > 5000:
        raise ValueError("Réglages de budget invalides")
    propres = {}
    for k, v in reglages.items():
        if not isinstance(k, str) or len(k) > 40:
            continue
        if isinstance(v, (int, float)) and 0 <= v <= 1_000_000:
            propres[k] = v
        elif isinstance(v, str) and len(v) <= 40:
            propres[k] = v
    with _verrou, R.verrou():
        b = budgets()
        b[pays_fr(pays)[:60]] = propres
        _ecrire(BUDGETS, b)
    return propres


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["manquants"]:
        m = manquants()
        print("Aucun pays manquant." if not m else "Pays sans fiche (ou fiche de plus de 6 mois) : " + ", ".join(m))
    elif a[:1] == ["voir"] and len(a) == 2:
        print(json.dumps(charger()["pays"].get(pays_fr(a[1]), {}), ensure_ascii=False, indent=1))
    elif a[:1] == ["ajouter"] and len(a) == 2:
        try:
            ajouter(a[1])
        except ValueError as e:
            sys.exit(f"Refusé : {e}")
    else:
        print(__doc__)
