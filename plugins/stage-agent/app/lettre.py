#!/usr/bin/env python3
"""Génère une lettre de motivation à partir d'un modèle Word.

Le modèle est celui de l'élève (documents/modele-lettre.docx) s'il en a un, sinon le modèle générique
fourni (modeles/modele-lettre.docx). Marges, polices et mise en page sont conservées ; l'en-tête (nom,
adresse, téléphone, e-mail) vient du profil, la signature d'une image documents/signature.png si
elle existe. Seuls la date, le destinataire, l'objet, la formule d'appel, les paragraphes et la
formule de politesse viennent du contenu.

Usage :
    python3 agent/lettre.py contenu.json sortie.docx [--pdf]

contenu.json :
{
  "date": "30 November 2026",
  "destinataire": ["Acme Automation GmbH", "Munich, Germany"],
  "objet_label": "Subject :",
  "objet": "Application for the Automation Engineering Internship",
  "salutation": "Dear Sir or Madam,",
  "paragraphes": ["...", "...", "...", "..."],
  "formule": "Yours faithfully,"
}
"""
import json
import os
import pathlib
import shutil
import tempfile
import re
import subprocess
import sys
import zipfile
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemins as C  # noqa: E402

RACINE = C.ESPACE

# Index des paragraphes dans le gabarit (voir la structure du .docx)
P_DATE, P_VIDE, P_DEST, P_OBJET, P_SALUT, P_CORPS = 5, 6, 7, 10, 12, 14
P_FORMULE, P_NOM, P_SIGNATURE = 22, 23, 24
NB_PARAGRAPHES_GABARIT = 25



def gabarit():
    """(chemin, personnel?) du modèle de lettre : celui de l'élève s'il en a un, sinon le modèle générique."""
    perso = os.path.join(C.DOCUMENTS, "modele-lettre.docx")
    if os.path.isfile(perso):
        return perso, True
    return os.path.join(C.MODELES, "modele-lettre.docx"), False


def candidat():
    import profil as P
    return P.charger()["candidat"]


def _paragraphes(xml):
    debut = xml.index("<w:body>") + len("<w:body>")
    fin = xml.index("<w:sectPr")
    corps = xml[debut:fin]
    ps = re.findall(r"<w:p[ >].*?</w:p>", corps, re.S)
    if len(ps) != NB_PARAGRAPHES_GABARIT or "".join(ps) != corps:
        raise RuntimeError("Le gabarit de lettre a changé de structure : mettre à jour lettre.py")
    return xml[:debut], ps, xml[fin:]


def _sans_ids(p):
    return re.sub(r' w14:(paraId|textId)="[^"]*"', "", p)


def _rpr(p):
    m = re.search(r"<w:r[ >].*?(<w:rPr>.*?</w:rPr>)", p, re.S)
    return m.group(1) if m else ""


def _run(rpr, texte):
    return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(texte)}</w:t></w:r>'


def _avec_texte(p, *textes):
    """Remplace tous les runs du paragraphe par un run par texte, même style."""
    rpr = _rpr(p)
    ouverture = re.match(r"<w:p[ >][^>]*>|<w:p>", p).group(0)
    ppr = re.search(r"<w:pPr>.*?</w:pPr>", p, re.S)
    ppr = ppr.group(0) if ppr else ""
    return ouverture + ppr + "".join(_run(rpr, t) for t in textes) + "</w:p>"


def generer_docx(contenu, sortie, cand=None):
    cand = cand or candidat()
    chemin_gabarit, personnel = gabarit()
    with zipfile.ZipFile(chemin_gabarit) as z:
        xml = z.read("word/document.xml").decode("utf-8")
        autres = {n: z.read(n) for n in z.namelist() if n != "word/document.xml"}

    tete, ps, queue = _paragraphes(xml)
    vide = _sans_ids(ps[P_VIDE])
    paras = contenu["paragraphes"]
    if not 2 <= len(paras) <= 6:
        raise ValueError("La lettre doit avoir entre 2 et 6 paragraphes")

    nom_complet = f"{cand.get('prenom', '')} {cand.get('nom', '')}".strip() or "Prénom Nom"
    lignes = [l for l in (cand.get("adresse") or []) if l] + [cand.get("telephone", ""), cand.get("email", "")]
    nouveau = [_avec_texte(ps[0], nom_complet)] + [_sans_ids(_avec_texte(ps[1], l)) for l in lignes if l]
    nouveau.append(_avec_texte(ps[P_DATE], contenu["date"]))
    nouveau.append(vide)
    for ligne in contenu["destinataire"]:
        nouveau.append(_sans_ids(_avec_texte(ps[P_DEST], ligne)))
    nouveau.append(vide)
    nouveau.append(_avec_texte(ps[P_OBJET], contenu.get("objet_label", "Subject :"), " " + contenu["objet"]))
    nouveau.append(vide)
    nouveau.append(_avec_texte(ps[P_SALUT], contenu.get("salutation", "Dear Sir or Madam,")))
    nouveau.append(vide)
    for texte in paras:
        nouveau.append(_sans_ids(_avec_texte(ps[P_CORPS], texte)))
        nouveau.append(_sans_ids(vide))
    nouveau.append(_avec_texte(ps[P_FORMULE], contenu.get("formule", "Yours faithfully,")))
    nouveau.append(_avec_texte(ps[P_NOM], nom_complet))
    signature = os.path.join(C.DOCUMENTS, "signature.png")
    if personnel:
        nouveau.append(ps[P_SIGNATURE])  # la signature déjà présente dans le modèle de l'élève
    elif os.path.isfile(signature):
        nouveau.append(ps[P_SIGNATURE])
        with open(signature, "rb") as f:
            autres["word/media/image1.png"] = f.read()
    else:
        nouveau.append(vide)  # pas de signature fournie

    xml_final = tete + "".join(nouveau) + queue
    os.makedirs(os.path.dirname(os.path.abspath(sortie)), exist_ok=True)
    with zipfile.ZipFile(sortie, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", autres.pop("[Content_Types].xml"))
        z.writestr("word/document.xml", xml_final)
        for nom, data in autres.items():
            z.writestr(nom, data)
    return sortie


def texte_pdf(pdf):
    """Texte d'un PDF pour vérifier son contenu (PDFKit sur Mac). None si le système ne sait pas le lire."""
    if not C.MAC:
        return None
    js = ("ObjC.import('PDFKit'); var p = $.PDFDocument.alloc.initWithURL($.NSURL.fileURLWithPath(%s)); "
          "p ? ObjC.unwrap(p.string) : ''") % json.dumps(os.path.abspath(pdf))
    r = subprocess.run(["osascript", "-l", "JavaScript", "-e", js], capture_output=True, text=True, timeout=60)
    return r.stdout


SANS_FENETRE = 0x08000000 if C.WINDOWS else 0


def _soffice():
    for nom in ("soffice", "libreoffice"):
        trouve = shutil.which(nom)
        if trouve:
            return trouve
    for chemin in ("/Applications/LibreOffice.app/Contents/MacOS/soffice",
                   r"C:\Program Files\LibreOffice\program\soffice.exe",
                   r"C:\Program Files (x86)\LibreOffice\program\soffice.exe"):
        if os.path.isfile(chemin):
            return chemin
    return None


def _word_mac(docx, pdf):
    if not (C.MAC and os.path.isdir("/Applications/Microsoft Word.app")):
        return False
    nom = os.path.basename(docx).replace('"', "")
    script = f'''
set inF to POSIX file "{docx}"
tell application "Microsoft Word"
  open inF
  set d to missing value
  repeat 60 times
    try
      set d to document "{nom}"
      exit repeat
    end try
    delay 0.5
  end repeat
  if d is missing value then error "Word n'a pas ouvert {nom}"
  save as d file name "{pdf}" file format format PDF
  close d saving no
end tell'''
    subprocess.run(["osascript", "-e", script], check=True, capture_output=True, timeout=180)
    return os.path.exists(pdf)


def _word_windows(docx, pdf):
    if not C.WINDOWS:
        return False
    script = ("$w = New-Object -ComObject Word.Application; $w.Visible = $false; $w.DisplayAlerts = 0; "
              "try { $d = $w.Documents.Open($args[0], $false, $true); $d.ExportAsFixedFormat($args[1], 17); "
              "$d.Close(0) } finally { $w.Quit() }")
    subprocess.run(["powershell", "-NoProfile", "-Command", script, docx, pdf], check=True, capture_output=True,
                   timeout=180, creationflags=SANS_FENETRE)
    return os.path.exists(pdf)


def _libreoffice(docx, pdf):
    exe = _soffice()
    if not exe:
        return False
    profil = tempfile.mkdtemp(prefix="stage-agent-lo-")   # profil isolé : marche même si LibreOffice est ouvert
    try:
        subprocess.run([exe, "-env:UserInstallation=" + pathlib.Path(profil).as_uri(), "--headless",
                        "--convert-to", "pdf", "--outdir", os.path.dirname(docx), docx],
                       check=True, capture_output=True, timeout=180, creationflags=SANS_FENETRE)
    finally:
        shutil.rmtree(profil, ignore_errors=True)
    return os.path.exists(pdf)


def moteurs_pdf():
    """Moteurs disponibles, dans l'ordre essayé (STAGE_AGENT_PDF=libreoffice|word pour forcer)."""
    ordre = [("word", _word_mac if C.MAC else _word_windows), ("libreoffice", _libreoffice)]
    force = os.environ.get("STAGE_AGENT_PDF", "").lower()
    if force:
        ordre = [m for m in ordre if m[0] == force] or ordre
    return ordre


def convertir_pdf(docx, verif=None):
    """Convertit en PDF avec Word (Mac ou Windows) ou LibreOffice. Renvoie le chemin du PDF ou None.

    Avec Word sur Mac, le document est retrouvé par son NOM (jamais « le document actif »). Si `verif` est
    donné et que le système sait lire le PDF, le PDF doit contenir ce texte, sinon il est rejeté."""
    docx = os.path.abspath(docx)
    pdf = os.path.splitext(docx)[0] + ".pdf"
    erreurs = []
    for nom, moteur in moteurs_pdf():
        if os.path.exists(pdf):
            os.remove(pdf)
        try:
            if moteur(docx, pdf):
                break
        except Exception as e:  # Word absent, fermé, bloqué, refus d'autorisation…
            erreurs.append(f"{nom} : {e}")
    else:
        print("Conversion PDF impossible (" + ("; ".join(erreurs) or "ni Word ni LibreOffice trouvé")
              + ") : le .docx sera joint à la place. Installe LibreOffice pour avoir des PDF.", file=sys.stderr)
        if os.path.exists(pdf):
            os.remove(pdf)
        return None
    if verif:
        texte = texte_pdf(pdf)
        norm = lambda t: " ".join(t.split()).lower()
        if texte is not None and norm(verif) not in norm(texte):
            os.remove(pdf)
            print(f"PDF incohérent (« {verif} » absent) : supprimé, le .docx sera joint à la place.", file=sys.stderr)
            return None
    return pdf


def nombre_pages(pdf):
    with open(pdf, "rb") as f:
        return len(re.findall(rb"/Type\s*/Page(?!s)", f.read()))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as f:
        c = json.load(f)
    d = generer_docx(c, sys.argv[2])
    print(d)
    if "--pdf" in sys.argv:
        print(convertir_pdf(d) or "(pas de PDF)")
