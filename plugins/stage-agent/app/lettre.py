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



def _structure_ok(chemin):
    try:
        with zipfile.ZipFile(chemin) as z:
            _paragraphes(z.read("word/document.xml").decode("utf-8"))
        return True
    except Exception:
        return False


def gabarit():
    """(chemin, personnel?) du modèle de lettre. Un modèle personnel (documents/modele-lettre.docx) n'est
    utilisé que s'il a exactement la structure attendue ; sinon, modèle générique (jamais d'échec)."""
    perso = os.path.join(C.DOCUMENTS, "modele-lettre.docx")
    if os.path.isfile(perso) and _structure_ok(perso):
        return perso, True
    return os.path.join(C.MODELES, "modele-lettre.docx"), False


MA_LETTRE = os.path.join(C.DOCUMENTS, "ma-lettre.docx")


def style_eleve():
    """Police, taille et marges de la lettre que l'élève a fournie (documents/ma-lettre.docx), bornées
    pour que la lettre tienne toujours sur une page. {} si pas de lettre ou illisible."""
    if not os.path.isfile(MA_LETTRE):
        return {}
    try:
        with zipfile.ZipFile(MA_LETTRE) as z:
            doc = z.read("word/document.xml").decode("utf-8", "replace")
            styles = z.read("word/styles.xml").decode("utf-8", "replace") if "word/styles.xml" in z.namelist() else ""
    except Exception:
        return {}
    style = {}
    polices = re.findall(r'<w:rFonts [^>]*w:ascii="([^"]+)"', doc)
    if not polices:
        polices = re.findall(r'<w:rPrDefault>.*?<w:rFonts [^>]*w:ascii="([^"]+)"', styles, re.S)
    if polices:
        police = max(set(polices), key=polices.count)
        if re.fullmatch(r"[A-Za-z0-9 \-]{2,40}", police):
            style["police"] = police
    tailles = [int(t) for t in re.findall(r'<w:sz w:val="(\d+)"/>', doc)]
    if not tailles:
        tailles = [int(t) for t in re.findall(r'<w:rPrDefault>.*?<w:sz w:val="(\d+)"', styles, re.S)]
    if tailles:
        style["taille"] = min(24, max(20, max(set(tailles), key=tailles.count)))   # 10 à 12 pt
    m = re.search(r"<w:pgMar ([^>]*)/>", doc)
    if m:
        a = dict(re.findall(r'w:(top|bottom|left|right)="(\d+)"', m.group(1)))
        if len(a) == 4:
            style["marges"] = {"top": min(1134, max(567, int(a["top"]))), "bottom": min(1134, max(567, int(a["bottom"]))),
                               "left": min(1417, max(567, int(a["left"]))), "right": min(1417, max(567, int(a["right"])))}
    return style


def _appliquer_style(xml, styles_xml, style):
    if style.get("taille"):
        xml = re.sub(r'<w:sz w:val="\d+"/>', f'<w:sz w:val="{style["taille"]}"/>', xml)
        xml = re.sub(r'<w:szCs w:val="\d+"/>', f'<w:szCs w:val="{style["taille"]}"/>', xml)
    if style.get("marges"):
        mg = style["marges"]
        xml = re.sub(r'(<w:pgMar [^>]*?)w:top="\d+"', rf'\1w:top="{mg["top"]}"', xml)
        xml = re.sub(r'(<w:pgMar [^>]*?)w:bottom="\d+"', rf'\1w:bottom="{mg["bottom"]}"', xml)
        xml = re.sub(r'(<w:pgMar [^>]*?)w:left="\d+"', rf'\1w:left="{mg["left"]}"', xml)
        xml = re.sub(r'(<w:pgMar [^>]*?)w:right="\d+"', rf'\1w:right="{mg["right"]}"', xml)
    if style.get("police") and styles_xml:
        f = escape(style["police"], {'"': "&quot;"})
        styles_xml = re.sub(r'(<w:rPrDefault>.*?<w:rFonts )[^>]*/>',
                            lambda m: m.group(1) + f'w:ascii="{f}" w:eastAsia="{f}" w:hAnsi="{f}" w:cs="{f}"/>',
                            styles_xml, count=1, flags=re.S)
    return xml, styles_xml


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
    if not personnel:
        style = style_eleve()
        if style:
            styles_xml = autres.get("word/styles.xml", b"").decode("utf-8")
            xml_final, styles_xml = _appliquer_style(xml_final, styles_xml, style)
            if styles_xml:
                autres["word/styles.xml"] = styles_xml.encode("utf-8")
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
    """Word pour Mac demande une autorisation par DOSSIER (« Octroyer l'accès au fichier »).

    Chaque lettre ayant son propre dossier, il la redemandait à chaque fois et la conversion échouait sans
    clic. On passe donc toujours par le même dossier de travail, à autoriser une seule fois. Un verrou évite
    que l'application et la recherche programmée pilotent Word en même temps."""
    if not (C.MAC and os.path.isdir("/Applications/Microsoft Word.app")):
        return False
    import systeme as S
    travail = os.path.join(os.path.dirname(C.PRIVE), "conversion")
    os.makedirs(travail, exist_ok=True)
    with S.verrou_fichier(os.path.join(C.PRIVE, "conversion.verrou")):
        copie = os.path.join(travail, os.path.basename(docx))
        sortie = os.path.splitext(copie)[0] + ".pdf"
        try:
            for x in (copie, sortie):
                if os.path.exists(x):
                    os.remove(x)
            shutil.copyfile(docx, copie)
            _piloter_word_mac(copie, sortie)
            if os.path.exists(sortie):
                shutil.copyfile(sortie, pdf)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            detail = (e.stderr or b"").decode("utf-8", "replace").strip()[:200] if e.stderr else "pas de réponse"
            raise RuntimeError(f"{detail}. Si Word affiche « Octroyer l'accès au fichier », clique Sélectionner puis "
                               "Octroyer l'accès : une seule fois suffit") from None
        finally:
            for x in (copie, sortie):
                if os.path.exists(x):
                    os.remove(x)
    return os.path.exists(pdf)


def _piloter_word_mac(docx, pdf):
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
    """Moteurs disponibles, dans l'ordre essayé (STAGE_AGENT_PDF=libreoffice|word pour forcer, aucun pour ne pas convertir)."""
    ordre = [("word", _word_mac if C.MAC else _word_windows), ("libreoffice", _libreoffice)]
    force = os.environ.get("STAGE_AGENT_PDF", "").lower()
    if force == "aucun":      # tests automatiques : pas de conversion
        return []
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
