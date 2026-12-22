"use strict";

/* ================================================================ données de référence */

const DOMAINES = [
  "Automatisme & contrôle-commande (PLC, SCADA, IHM)",
  "Industrie 4.0, MES & IIoT",
  "Robotique & cobotique",
  "Aéronautique & drones",
  "Spatial & défense",
  "Automobile & mobilité électrique",
  "Ferroviaire",
  "Énergie & renouvelables",
  "Eau & environnement",
  "Process, chimie & pharma",
  "Agroalimentaire",
  "Électronique & systèmes embarqués",
  "Génie industriel & Lean",
  "Qualité & amélioration continue",
  "Supply chain & logistique",
  "Maintenance & fiabilité",
  "Bâtiment intelligent & GTB",
  "Data & IA industrielle",
];

// visa: true = hors UE/EEE/Suisse → autorisation de stage à prévoir
const REGIONS = [
  ["Europe — Union européenne", false, [
    ["Allemagne", "🇩🇪"], ["Autriche", "🇦🇹"], ["Belgique", "🇧🇪"], ["Bulgarie", "🇧🇬"], ["Croatie", "🇭🇷"],
    ["Danemark", "🇩🇰"], ["Espagne", "🇪🇸"], ["Estonie", "🇪🇪"], ["Finlande", "🇫🇮"], ["Grèce", "🇬🇷"],
    ["Hongrie", "🇭🇺"], ["Irlande", "🇮🇪"], ["Italie", "🇮🇹"], ["Lettonie", "🇱🇻"], ["Lituanie", "🇱🇹"],
    ["Luxembourg", "🇱🇺"], ["Malte", "🇲🇹"], ["Pays-Bas", "🇳🇱"], ["Pologne", "🇵🇱"], ["Portugal", "🇵🇹"],
    ["Roumanie", "🇷🇴"], ["Slovaquie", "🇸🇰"], ["Slovénie", "🇸🇮"], ["Suède", "🇸🇪"], ["Tchéquie", "🇨🇿"]]],
  ["Europe — hors UE sans visa", false, [["Suisse", "🇨🇭"], ["Norvège", "🇳🇴"], ["Islande", "🇮🇸"]]],
  ["Royaume-Uni & Amérique du Nord", true, [["Royaume-Uni", "🇬🇧"], ["Canada", "🇨🇦"], ["États-Unis", "🇺🇸"]]],
  ["Asie-Pacifique", true, [["Singapour", "🇸🇬"], ["Malaisie", "🇲🇾"], ["Japon", "🇯🇵"], ["Corée du Sud", "🇰🇷"],
    ["Chine", "🇨🇳"], ["Hong Kong", "🇭🇰"], ["Inde", "🇮🇳"], ["Vietnam", "🇻🇳"], ["Thaïlande", "🇹🇭"],
    ["Australie", "🇦🇺"], ["Nouvelle-Zélande", "🇳🇿"]]],
  ["Moyen-Orient & Afrique", true, [["Émirats arabes unis", "🇦🇪"], ["Qatar", "🇶🇦"], ["Maroc", "🇲🇦"],
    ["Tunisie", "🇹🇳"], ["Sénégal", "🇸🇳"], ["Afrique du Sud", "🇿🇦"]]],
  ["Amérique latine", true, [["Mexique", "🇲🇽"], ["Brésil", "🇧🇷"], ["Chili", "🇨🇱"], ["Argentine", "🇦🇷"], ["Colombie", "🇨🇴"]]],
];
const DRAPEAU = {}; const VISA = {};
for (const [, visa, pays] of REGIONS) for (const [n, f] of pays) { DRAPEAU[n] = f; VISA[n] = visa; }
const ALIAS_PAYS = { belgium: "Belgique", ireland: "Irlande", germany: "Allemagne", switzerland: "Suisse", netherlands: "Pays-Bas",
  spain: "Espagne", italy: "Italie", portugal: "Portugal", denmark: "Danemark", sweden: "Suède", finland: "Finlande", norway: "Norvège",
  "united kingdom": "Royaume-Uni", uk: "Royaume-Uni", canada: "Canada", luxembourg: "Luxembourg", austria: "Autriche", poland: "Pologne",
  singapore: "Singapour", malaysia: "Malaisie", "united states": "États-Unis", usa: "États-Unis", japan: "Japon", australia: "Australie",
  slovenia: "Slovénie", slovakia: "Slovaquie", thailand: "Thaïlande", iceland: "Islande", "new zealand": "Nouvelle-Zélande", "south korea": "Corée du Sud" };
const paysFr = p => DRAPEAU[p] ? p : (ALIAS_PAYS[(p || "").toLowerCase()] || p);
const drapeau = p => DRAPEAU[paysFr(p)] || "🌍";

const LANGUES = ["Anglais", "Français", "Allemand", "Espagnol", "Néerlandais", "Italien", "Portugais"];
const TAILLES = ["Startup", "PME", "Grand groupe"];
const REPONSES = ["Aucune", "Automatique", "Entretien", "Test", "Refus", "Offre"];
const LIB_REPONSE = { Automatique: "Accusé de réception", Entretien: "Entretien", Test: "Test / évaluation", Refus: "Refus", Offre: "Offre" };
const TON_REPONSE = { Automatique: "", Entretien: "ok", Test: "ok", Offre: "ok", Refus: "danger" };

const FUSEAUX = [["Europe/Paris", "Paris · Europe centrale (Allemagne, Suède, Pays-Bas…)"], ["Europe/London", "Londres (Royaume-Uni, Irlande, Portugal)"],
  ["Europe/Helsinki", "Helsinki (Finlande, pays baltes, Grèce)"], ["America/New_York", "New York (États-Unis, côte Est)"], ["America/Chicago", "Chicago (États-Unis, Centre)"],
  ["America/Denver", "Denver (États-Unis, Rocheuses)"], ["America/Los_Angeles", "Los Angeles (États-Unis, côte Ouest)"], ["America/Toronto", "Toronto (Canada, Est)"],
  ["Asia/Bangkok", "Bangkok (Thaïlande, Vietnam)"], ["Asia/Kuala_Lumpur", "Kuala Lumpur (Malaisie)"], ["Asia/Singapore", "Singapour"], ["Asia/Tokyo", "Tokyo (Japon, Corée)"],
  ["Australia/Sydney", "Sydney (Australie)"]];
const FUSEAU_PAYS = { "Royaume-Uni": "Europe/London", Irlande: "Europe/London", Portugal: "Europe/London", Finlande: "Europe/Helsinki", Estonie: "Europe/Helsinki",
  Lettonie: "Europe/Helsinki", Lituanie: "Europe/Helsinki", Grèce: "Europe/Helsinki", Roumanie: "Europe/Helsinki", Bulgarie: "Europe/Helsinki",
  "États-Unis": "America/New_York", Canada: "America/Toronto", Thaïlande: "Asia/Bangkok", Vietnam: "Asia/Bangkok", Malaisie: "Asia/Kuala_Lumpur",
  Singapour: "Asia/Singapore", Japon: "Asia/Tokyo", "Corée du Sud": "Asia/Tokyo", Australie: "Australia/Sydney" };

/* ================================================================ icônes (traits) */

const ICONES = {
  accueil: "M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z",
  valider: "M22 2 11 13M22 2l-7 20-4-9-9-4z",
  portail: "M15 3h6v6M10 14 21 3M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6",
  relance: "M3 12a9 9 0 1 0 3-6.7L3 8M3 3v5h5",
  suivi: "M3 3v18h18M7 15l4-4 3 3 6-6",
  profil: "M20 21a8 8 0 1 0-16 0M12 13a5 5 0 1 0 0-10 5 5 0 0 0 0 10z",
  reglages: "M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z",
  recherche: "M11 19a8 8 0 1 0 0-16 8 8 0 0 0 0 16zM21 21l-4.3-4.3",
  etincelle: "M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9zM19 15l.9 2.1L22 18l-2.1.9L19 21l-.9-2.1L16 18l2.1-.9z",
  check: "M20 6 9 17l-5-5",
  alerte: "M12 9v4M12 17h.01M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z",
  fichier: "M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8zM14 2v6h6",
  courrier: "M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2zM22 6l-10 7L2 6",
  lien: "M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7",
  x: "M18 6 6 18M6 6l12 12",
  calendrier: "M8 2v4M16 2v4M3 10h18M5 4h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z",
  globe: "M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20zM2 12h20M12 2a15 15 0 0 1 0 20M12 2a15 15 0 0 0 0 20",
  fleche: "M9 18l6-6-6-6",
  cle: "M21 2l-2 2m-7.6 7.6a5.5 5.5 0 1 1-7.8 7.8 5.5 5.5 0 0 1 7.8-7.8zm0 0L15.5 7.5m0 0 3 3L22 7l-3-3m-3.5 3.5L19 4",
  plus: "M12 5v14M5 12h14",
  annuler: "M3 7v6h6M21 17a9 9 0 0 0-15-6.7L3 13",
  soleil: "M12 17a5 5 0 1 0 0-10 5 5 0 0 0 0 10zM12 1v2M12 21v2M4.2 4.2l1.4 1.4M18.4 18.4l1.4 1.4M1 12h2M21 12h2M4.2 19.8l1.4-1.4M18.4 5.6l1.4-1.4",
  lune: "M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z",
  auto: "M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20zM12 2v20",
  boite: "M22 12h-6l-2 3h-4l-2-3H2M5.5 5.1 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.5-6.9A2 2 0 0 0 16.8 4H7.2a2 2 0 0 0-1.7 1.1z",
  micro: "M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3zM19 10v2a7 7 0 0 1-14 0v-2M12 19v3",
  valise: "M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M4 7h16a1 1 0 0 1 1 1v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a1 1 0 0 1 1-1zM3 13h18",
  telecharger: "M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3",
  video: "M23 7l-7 5 7 5zM3 5h11a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z",
  panier: "M6 6h15l-1.5 9h-12zM6 6 5 3H2M9 21a1 1 0 1 0 0-2 1 1 0 0 0 0 2zM18 21a1 1 0 1 0 0-2 1 1 0 0 0 0 2z",
  tasse: "M17 8h1a4 4 0 0 1 0 8h-1M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4zM6 2v2M10 2v2M14 2v2",
  bus: "M6 3h12a2 2 0 0 1 2 2v12H4V5a2 2 0 0 1 2-2zM4 11h16M7 17v3M17 17v3M8 14h.01M16 14h.01",
  telephone: "M7 2h10a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zM11 18h2",
  loisirs: "M12 2l3 7h7l-5.5 4.5 2 7.5L12 16.5 5.5 21l2-7.5L2 9h7z",
  euro: "M18 7a7 7 0 1 0 0 10M4 10h10M4 14h10",
};
function ic(nom, cls = "i") {
  const ns = "http://www.w3.org/2000/svg";
  const s = document.createElementNS(ns, "svg");
  s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("class", cls); s.setAttribute("aria-hidden", "true");
  const p = document.createElementNS(ns, "path"); p.setAttribute("d", ICONES[nom]); s.append(p);
  return s;
}

/* ================================================================ utilitaires */

function h(tag, attrs = {}, ...enfants) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k === "class") e.className = v;
    else if (k === "style" && typeof v === "object") for (const [sk, sv] of Object.entries(v)) { if (sk.startsWith("--")) e.style.setProperty(sk, sv); else e.style[sk] = sv; }
    else if (k.startsWith("on") && typeof v === "function") e.addEventListener(k.slice(2), v);
    else if (k === "value") e.value = v;
    else e.setAttribute(k, v === true ? "" : v);
  }
  for (const x of enfants.flat(Infinity)) {
    if (x === null || x === undefined || x === false) continue;
    e.append(x instanceof Node ? x : document.createTextNode(String(x)));
  }
  return e;
}
const $ = s => document.querySelector(s);
const JOUR = 86400000;
const dateISO = s => new Date(String(s).slice(0, 10) + "T12:00:00");
const fmtDate = (s, lang = "fr") => s ? dateISO(s).toLocaleDateString(lang === "en" ? "en-GB" : "fr-FR", { day: "numeric", month: "long", year: "numeric" }) : "—";
const fmtCourt = s => s ? dateISO(s).toLocaleDateString("fr-FR", { day: "numeric", month: "short" }) : "—";
const semaines = st => Math.round((dateISO(st.fin) - dateISO(st.debut)) / JOUR / 7);
const nomFichier = p => p.split("/").pop();
const MSG = () => (E && E.messagerie) || {};
const nomMessagerie = () => ({ microsoft: "Outlook (école)", gmail: "Gmail", manuel: "Envoi manuel" })[MSG().fournisseur] || "Messagerie";
const CAND = () => (E && E.profil && E.profil.candidat) || {};
const nomComplet = () => `${CAND().prenom || ""} ${CAND().nom || ""}`.trim() || "Prénom Nom";
const villeDepart = () => CAND().ville_depart || "ta ville";
const ecole = () => CAND().ecole || "ton école";
const fmtDateHeure = iso => iso ? new Date(iso).toLocaleString("fr-FR", { weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }) : "—";
function ilYa(iso) {
  if (!iso) return "jamais";
  const m = Math.round((Date.now() - new Date(iso)) / 60000);
  if (m < 1) return "à l'instant";
  if (m < 60) return `il y a ${m} min`;
  if (m < 24 * 60) return `il y a ${Math.round(m / 60)} h`;
  return "le " + fmtDateHeure(iso);
}

function couleurAvatar(nom) {
  let x = 0; for (const c of nom) x = (x * 31 + c.charCodeAt(0)) >>> 0;
  const teinte = x % 360;
  return `linear-gradient(135deg, hsl(${teinte} 70% 55%), hsl(${(teinte + 40) % 360} 70% 45%))`;
}
const avatar = nom => h("div", { class: "avatar", style: { background: couleurAvatar(nom) } }, (nom.match(/[A-Za-zÀ-ÿ0-9]/) || ["?"])[0].toUpperCase());

function lienExterne(url, ...contenu) {
  try { const u = new URL(url); if (u.protocol === "https:" || u.protocol === "http:") return h("a", { href: u.href, target: "_blank", rel: "noopener noreferrer" }, ...contenu); } catch (e) {}
  return h("span", {}, ...contenu);
}

/* ================================================================ état & API */

const JETON = document.querySelector('meta[name="jeton"]').content;
let E = null;                 // état serveur
let brouillonProfil = null;   // profil en cours d'édition
let profilModifie = false;
const sel = { valider: null, portail: null, entretiens: null };
let prepCache = {};          // contenu des dossiers de préparation, par chemin
let filtreRep = "a_traiter";
const msgOuverts = new Set();
const ongletDetail = {};
const brouillonsMail = {};   // modifications non enregistrées du mail, par candidature
let filtreSuivi = "tout";

async function charger() {
  const r = await fetch("/api/etat", { cache: "no-store" });
  E = await r.json();
  prepCache = {};
  brouillonMoi = null;
  if (!profilModifie) brouillonProfil = structuredClone(E.profil);
  rendre();
}
async function api(chemin, donnees = {}) {
  const r = await fetch(chemin, { method: "POST", headers: { "Content-Type": "application/json", "X-Jeton": JETON }, body: JSON.stringify(donnees) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.erreur || "Erreur inattendue");
  return j;
}
const act = (id, action, d) => api(`/api/${encodeURIComponent(id)}/${action}`, d);

function toast(msg, erreur = false) {
  const t = h("div", { class: "toast" + (erreur ? " erreur" : ""), role: "status" }, h("div", { class: "ic" }, ic(erreur ? "alerte" : "check")), h("div", {}, msg));
  $("#toasts").append(t);
  setTimeout(() => { t.style.transition = "opacity .3s"; t.style.opacity = "0"; setTimeout(() => t.remove(), 300); }, erreur ? 7000 : 3500);
}

async function faire(bouton, fn, msg) {
  if (bouton) bouton.disabled = true;
  try { const r = await fn(); if (msg) toast(msg); await charger(); return r; }
  catch (e) { toast(e.message, true); if (bouton) bouton.disabled = false; }
}

function confirmer({ titre, texte, icone = "valider", lignes = [], ok = "Confirmer", danger = false, secondaire = null }) {
  return new Promise(res => {
    const d = $("#dlg");
    const fin = v => { d.close(); res(v); };
    const bOk = h("button", { class: "btn " + (danger ? "danger" : "primaire"), onclick: () => fin(true) }, ok);
    d.replaceChildren(
      h("div", { class: "dlg-corps" },
        h("div", { class: "ic" }, ic(icone)),
        h("h3", {}, titre), texte ? h("p", {}, texte) : null,
        lignes.length ? h("div", { class: "recap" }, lignes.map(([k, v]) => h("div", {}, h("span", {}, k), h("span", {}, v)))) : null),
      h("div", { class: "dlg-pied" }, h("button", { class: "btn", onclick: () => fin(false) }, "Annuler"),
        secondaire ? h("button", { class: "btn", onclick: () => fin("secondaire") }, ic("calendrier"), secondaire) : null, bOk));
    d.oncancel = e => { e.preventDefault(); fin(false); };
    d.showModal(); bOk.focus();
  });
}

/* ================================================================ dérivés */

const C = () => E.candidatures;
const R_ = () => E.reponses || [];
const messagesDe = id => R_().filter(r => r.candidature_id === id).sort((a, b) => (a.date > b.date ? 1 : -1));
const attendLecture = c => R_().some(r => r.candidature_id === c.id && r.statut === "nouvelle" && r.classement_auto !== "Automatique");
const estRelanceDue = c => c.statut === "Envoyée" && c.mode === "mail" && ["Aucune", "Automatique"].includes(c.reponse) && !c.date_relance && c.relance_due && c.relance_due <= E.aujourdhui && !attendLecture(c);
const aPreparer = c => ["Entretien", "Test"].includes(c.reponse) && !c.preparation;
const listes = {
  reponses: () => R_().filter(r => r.statut === "nouvelle"),
  entretiens: () => C().filter(c => ["Entretien", "Test", "Offre"].includes(c.reponse)),
  valider: () => C().filter(c => c.statut === "À valider" || c.statut === "Programmée"),
  portail: () => C().filter(c => c.statut === "À compléter (portail)"),
  relances: () => C().filter(estRelanceDue),
  suivi: () => C().filter(c => ["Envoyée", "Soumise (portail)", "Rejetée", "Erreur"].includes(c.statut)),
};
const trier = l => l.slice().sort((a, b) => b.pertinence - a.pertinence || (b.date_trouvee > a.date_trouvee ? 1 : -1));

/* ================================================================ routage */

const ROUTES = [
  ["accueil", "Accueil", "accueil"], ["valider", "À valider", "valider"], ["portail", "Portails", "portail"],
  ["relances", "Relances", "relance"], ["veille", "Veille", "recherche"], ["reponses", "Réponses", "boite"], ["entretiens", "Entretiens", "calendrier"], ["suivi", "Suivi", "suivi"],
  ["budget", "Coût de la vie", "euro"], ["profil", "Profil & critères", "profil"], ["reglages", "Réglages", "reglages"],
];
const route = () => (location.hash.replace(/^#\/?/, "").split("/")[0]) || "accueil";

function rendreSidebar() {
  const r = route();
  const compte = { valider: listes.valider().length, portail: listes.portail().length, relances: listes.relances().length,
    reponses: listes.reponses().length, entretiens: C().filter(aPreparer).length,
    veille: (E.veille || []).filter(x => x.statut === "Offre publiée").length };
  const lien = ([cle, lib, icone]) => h("a", { href: "#/" + cle, class: r === cle ? "actif" : "", "aria-current": r === cle ? "page" : null },
    ic(icone), h("span", {}, lib), cle in compte ? h("span", { class: "compte" + (compte[cle] ? "" : " zero") }, compte[cle]) : null);
  $("#sidebar").replaceChildren(
    h("div", { class: "brand" }, h("div", { class: "logo" }, ic("valider")), h("div", {}, h("b", {}, "Stage Agent"), h("span", {}, "Stages à l'étranger"))),
    h("nav", { class: "nav", "aria-label": "Navigation" },
      ROUTES.slice(0, 1).map(lien),
      h("div", { class: "nav-titre" }, "Candidatures"), ROUTES.slice(1, 5).map(lien),
      h("div", { class: "nav-titre" }, "Retours"), ROUTES.slice(5, 8).map(lien),
      h("div", { class: "nav-titre" }, "Départ"), ROUTES.slice(8, 9).map(lien),
      h("div", { class: "nav-titre" }, "Configuration"), ROUTES.slice(9).map(lien)),
    h("div", { class: "sidebar-bas" }, selecteurTheme(),
      h("a", { class: "statut-gmail", href: "#/reglages" }, h("span", { class: "point " + (E.smtp_pret ? "on" : "off") }),
        E.smtp_pret ? `${nomMessagerie()} · ${E.envoyes_aujourdhui}/${E.plafond} aujourd'hui` : "Envoi manuel (Réglages)")));
}

function themeActuel() {
  try { return localStorage.getItem("stage-theme") || "auto"; } catch (e) { return "auto"; }
}
function appliquerTheme(t) {
  try { if (t === "auto") localStorage.removeItem("stage-theme"); else localStorage.setItem("stage-theme", t); } catch (e) {}
  if (t === "auto") delete document.documentElement.dataset.theme; else document.documentElement.dataset.theme = t;
  const sombre = t === "dark" || (t === "auto" && matchMedia("(prefers-color-scheme: dark)").matches);
  document.querySelector('meta[name="theme-color"]')?.setAttribute("content", sombre ? "#0c0c0e" : "#4f46e5");
  rendreSidebar();
}
function selecteurTheme() {
  const t = themeActuel();
  const b = (cle, icone, lib) => h("button", { type: "button", title: lib, "aria-label": lib, "aria-pressed": String(t === cle), onclick: () => appliquerTheme(cle) }, ic(icone));
  return h("div", { class: "theme", role: "group", "aria-label": "Apparence" }, b("light", "soleil", "Mode clair"), b("dark", "lune", "Mode sombre"), b("auto", "auto", "Comme le système"));
}

/* ---- mises à jour du plugin ---- */
let MAJ = null;
const MAC = /Mac/.test(navigator.platform || navigator.userAgent);
function majMasquee(v) { try { return localStorage.getItem("stage-maj-masquee") === v; } catch (e) { return false; } }
async function verifierMiseAJour(forcer = false) {
  try {
    const r = await fetch("/api/mise-a-jour" + (forcer ? "?forcer=1" : ""), { cache: "no-store" });
    MAJ = await r.json();
  } catch (e) { MAJ = null; }
  if (E) rendre();
  return MAJ;
}
function bandeauMiseAJour() {
  if (!MAJ || !MAJ.disponible || majMasquee(MAJ.derniere)) return null;
  const copier = (txt, msg) => navigator.clipboard.writeText(txt).then(() => toast(msg), () => toast("Copie impossible : recopie-le à la main.", true));
  return h("div", { class: "bandeau-maj", role: "status" },
    h("div", { class: "ic" }, ic("etincelle")),
    h("div", { class: "corps" },
      h("b", {}, `Nouvelle version ${MAJ.derniere} de Stage Agent`, h("span", {}, ` (tu as la ${MAJ.actuelle})`)),
      MAJ.nouveautes.length ? h("ul", {}, MAJ.nouveautes.map(n => h("li", {}, n))) : null,
      MAJ.mode === "plugin" ? h("ol", {},
        h("li", {}, "Dans Claude (onglet Code), tape ", h("code", {}, "/plugin"), ", onglet ", h("i", {}, "Installed"), ", choisis ", h("i", {}, "stage-agent"), " puis ", h("i", {}, "Update now"), " (si tu l'as ajouté par ", h("i", {}, "Personnaliser › Plugins"), ", il se met à jour depuis ton compte Claude)."),
        h("li", {}, "Relance l'application : ", h("code", {}, "/stage-agent:ouvrir"), ". Tes candidatures et réglages ne bougent pas."))
      : h("ol", {}, h("li", {}, "Dans Claude (onglet Code), envoie : ", h("code", {}, `Mets à jour Stage Agent : ${MAJ.lien}`), ". Claude remplace le code et relance l'application ; tes candidatures et réglages ne bougent pas.")),
      MAJ.mode === "plugin" ? h("small", {}, "Pour ne plus y penser : ", h("code", {}, "/plugin"), " › ", h("i", {}, "Marketplaces"), " › ", h("i", {}, MAJ.catalogue), " › active la mise à jour automatique.") : null),
    h("div", { class: "actions" },
      MAJ.mode === "plugin"
        ? h("button", { class: "btn primaire petit", onclick: () => copier("/plugin", "« /plugin » copié : colle-le dans Claude") }, ic("fichier"), "Copier /plugin")
        : h("button", { class: "btn primaire petit", onclick: () => copier(`Mets à jour Stage Agent : ${MAJ.lien}`, "Demande copiée : colle-la dans Claude") }, ic("fichier"), "Copier la demande"),
      h("button", { class: "btn fantome petit", onclick: () => { try { localStorage.setItem("stage-maj-masquee", MAJ.derniere); } catch (e) {} rendre(); } }, "Plus tard")));
}

function rendre() {
  if (!E) return;
  rendreSidebar();
  const r = route();
  const vues = { accueil: vueAccueil, valider: () => vueListe("valider"), portail: () => vueListe("portail"), relances: vueRelances, reponses: vueReponses, entretiens: vueEntretiens, budget: vueCoutVie, veille: vueVeille, suivi: vueSuivi, profil: vueProfil, reglages: vueReglages };
  const main = $("#main");
  const ancienne = main.dataset.route;
  main.replaceChildren(bandeauMiseAJour() || "", h("div", { class: "vue" }, (vues[r] || vueAccueil)()));
  main.dataset.route = r;
  if (ancienne !== r) window.scrollTo(0, 0);
  rendreBarreSauver();
}
window.addEventListener("hashchange", rendre);

function pageTete(titre, sous, ...actions) {
  return h("div", { class: "page-tete" }, h("div", {}, h("h1", {}, titre), sous ? h("p", {}, sous) : null), actions.length ? h("div", { style: { display: "flex", gap: "8px" } }, actions) : null);
}

/* ================================================================ accueil */

async function lancerClaude(btn, chemin, titre, suite = "", donnees = {}) {
  const r = await faire(btn, () => api(chemin, donnees), null);
  if (!r) return;
  await confirmer({
    titre, icone: "etincelle", ok: "Compris",
    texte: (r.claude_ouvert
      ? `La demande est copiée dans ton presse-papiers et Claude s'ouvre. Colle-la (${MAC ? "⌘V" : "Ctrl+V"}) dans une nouvelle conversation de l'onglet Code.`
      : `La demande est copiée dans ton presse-papiers. Ouvre Claude et colle-la (${MAC ? "⌘V" : "Ctrl+V"}) dans une nouvelle conversation de l'onglet Code.`) + (suite ? " " + suite : ""),
    lignes: [["Demande", r.prompt]],
  });
}
function programmerRecherche(btn) {
  try { localStorage.setItem("stage-planifiee", "1"); } catch (e) {}
  return lancerClaude(btn, "/api/planifier", "Recherche quotidienne", "Claude te demandera de confirmer l'heure, puis créera la tâche. Elle tourne quand l'application Claude est ouverte.");
}
function planifiee() { try { return localStorage.getItem("stage-planifiee") === "1"; } catch (e) { return false; } }
const lancerRecherche = btn => lancerClaude(btn, "/api/recherche", "Demande de recherche prête", "Les candidatures apparaîtront ici, à valider.");

function vueAccueil() {
  const st = E.profil.stage;
  const jours = Math.max(0, Math.ceil((dateISO(st.debut) - dateISO(E.aujourdhui)) / JOUR));
  const tout = C();
  const actives = tout.filter(c => c.statut !== "Rejetée");
  const envoyees = tout.filter(c => c.statut === "Envoyée" || c.statut === "Soumise (portail)");
  const reponses = envoyees.filter(c => c.reponse !== "Aucune");
  const entretiens = tout.filter(c => ["Entretien", "Test", "Offre"].includes(c.reponse));
  const aValider = listes.valider().length, portails = listes.portail().length, relances = listes.relances().length;

  const btnRecherche = h("button", { class: "btn blanc", onclick: e => lancerRecherche(e.currentTarget) }, ic("etincelle"), "Lancer une recherche");
  const hero = h("section", { class: "hero" },
    h("div", {},
      h("h2", {}, CAND().prenom ? `Bonjour ${CAND().prenom}` : "Bonjour"),
      h("p", {}, aValider + portails
        ? `${aValider} candidature${aValider > 1 ? "s" : ""} à valider et ${portails} portail${portails > 1 ? "s" : ""} à compléter. L'agent prépare, toi seul décides de l'envoi.`
        : "Rien à valider pour l'instant. Lance une recherche ou ajuste tes critères."),
      h("div", { style: { display: "flex", gap: "8px", flexWrap: "wrap" } }, btnRecherche,
        h("a", { class: "btn", href: "#/profil" }, ic("profil"), "Mes critères"))),
    h("div", { class: "compte-a-rebours" }, h("b", {}, jours), h("span", {}, `jours avant le ${fmtDate(st.debut)}`), h("div", { style: { fontSize: "12px", opacity: ".75", marginTop: "6px" } }, `${semaines(st)} semaines · jusqu'au ${fmtCourt(st.fin)}`)));

  const stat = (icone, k, v, s) => h("div", { class: "carte stat" }, h("div", { class: "k" }, ic(icone), k), h("b", {}, v), h("small", {}, s));
  const stats = h("div", { class: "stats" },
    stat("recherche", "Pistes retenues", actives.length, "notées 4 ou 5 sur 5"),
    stat("valider", "Envoyées", envoyees.length, `${E.envoyes_aujourdhui}/${E.plafond} aujourd'hui`),
    stat("courrier", "Réponses", reponses.length, envoyees.length ? `${Math.round(100 * reponses.length / envoyees.length)} % de réponse` : "en attente"),
    stat("calendrier", "Entretiens", entretiens.length, "entretiens, tests, offres"));

  const max = Math.max(1, actives.length);
  const etape = (lib, n) => h("div", { class: "etape-ent" }, h("span", {}, lib), h("div", { class: "barre" }, h("i", { style: { width: (100 * n / max) + "%" } })), h("b", {}, n));
  const entonnoir = h("div", { class: "carte pad" }, h("h3", {}, "Pipeline"), h("p", { class: "desc" }, "De la piste trouvée à l'entretien."),
    h("div", { class: "entonnoir" }, etape("Retenues", actives.length), etape("Envoyées", envoyees.length), etape("Réponses", reponses.length), etape("Entretiens", entretiens.length)));

  const tache = (href, icone, titre, sous) => h("a", { class: "tache", href }, h("div", { class: "ic" }, ic(icone)), h("div", {}, h("b", {}, titre), h("small", {}, sous)), ic("fleche", "i fleche"));
  const taches = [];
  if (!E.profil.verifie) taches.push(tache("#/profil", "profil", "Vérifie tes critères", "Domaines, pays, dates : l'agent s'en sert à chaque recherche"));
  if (!planifiee() && E.version !== "dev") taches.push(h("button", { type: "button", class: "tache", onclick: e => programmerRecherche(e.currentTarget) }, h("div", { class: "ic" }, ic("calendrier")), h("div", {}, h("b", {}, "Programme la recherche quotidienne"), h("small", {}, "Claude cherche de nouvelles offres chaque matin à 8 h, sans rien envoyer")), ic("fleche", "i fleche")));
  if (!E.smtp_pret) taches.push(tache("#/reglages", "cle", "Connecte ta messagerie", MSG().microsoft_configure ? "Ton compte de l'école, en un clic" : "Pour envoyer en un clic"));
  const nbRep = listes.reponses().length;
  if (nbRep) taches.push(tache("#/reponses", "boite", `${nbRep} réponse${nbRep > 1 ? "s" : ""} à lire`, "Vérifie le classement proposé et valide"));
  for (const c of C().filter(c => c.reponse === "Offre" && !c.plan_depart)) taches.push(tache("#/entretiens", "valise", `Prépare ton départ chez ${c.entreprise}`, "Budget, logement et trajet"));
  for (const c of C().filter(aPreparer)) taches.push(tache("#/entretiens", "etincelle", `Prépare ton entretien avec ${c.entreprise}`, "Dossier de préparation à lancer"));
  for (const c of C().filter(c => c.entretien && c.entretien.debut_utc >= new Date().toISOString().slice(0, 16)))
    taches.push(tache("#/entretiens", "calendrier", `${c.entretien.format || "Entretien"} avec ${c.entreprise}`, fmtDateHeure(c.entretien.paris) + " (heure de Paris)"));
  const offresVeille = (E.veille || []).filter(x => x.statut === "Offre publiée");
  for (const x of offresVeille) taches.push(tache("#/veille", "recherche", `${x.entreprise} a publié une offre`, "Repérée par la veille : regarde le constat"));
  if (aValider) taches.push(tache("#/valider", "valider", `${aValider} candidature${aValider > 1 ? "s" : ""} à relire`, "Relis le mail et la lettre, puis confirme l'envoi"));
  if (portails) taches.push(tache("#/portail", "portail", `${portails} portail${portails > 1 ? "s" : ""} à compléter`, "Les fichiers sont prêts, à toi de postuler"));
  if (relances) taches.push(tache("#/relances", "relance", `${relances} relance${relances > 1 ? "s" : ""} à faire`, "Sans réponse depuis 7 jours"));
  const blocTaches = h("div", { class: "carte pad" }, h("h3", {}, "À faire"), h("p", { class: "desc" }, taches.length ? "Tes prochaines actions." : "Tout est à jour."),
    taches.length ? h("div", { class: "taches" }, taches) : h("p", { style: { color: "var(--muted)", margin: 0 } }, "Rien d'urgent. 🎉"));

  const cr = E.compte_rendu;
  const blocCR = h("div", { class: "carte pad" }, h("h3", {}, "Dernier compte rendu de l'agent"),
    h("p", { class: "desc" }, cr ? fmtDate(cr.date) : "Aucune recherche pour l'instant."), cr ? h("div", { class: "cr" }, markdown(cr.texte)) : null);

  return [hero, stats, h("div", { class: "grille-2" }, h("div", { style: { display: "grid", gap: "14px", alignContent: "start" } }, blocTaches, entonnoir), blocCR)];
}

function markdown(texte) {
  const frag = []; let liste = null, type = null, table = null;
  const RE_INLINE = /(\*\*[^*]+\*\*|\[[^\]]+\]\([^)\s]+\)|`[^`]+`)/;
  const inline = s => s.split(RE_INLINE).filter(Boolean).map(p => {
    if (/^\*\*[^*]+\*\*$/.test(p)) return h("b", {}, p.slice(2, -2));
    const m = p.match(/^\[([^\]]+)\]\(([^)\s]+)\)$/);
    if (m) return lienExterne(m[2], m[1]);
    if (/^`[^`]+`$/.test(p)) return h("code", {}, p.slice(1, -1));
    return p;
  });
  for (const ligne of texte.split("\n")) {
    const l = ligne.trimEnd();
    if (/^\s*\|.*\|\s*$/.test(l)) {
      liste = null;
      if (/^\s*\|[\s:|-]+\|\s*$/.test(l)) continue;
      const cellules = l.trim().slice(1, -1).split("|").map(x => x.trim());
      if (!table) { table = h("table", { class: "md-table" }); frag.push(h("div", { class: "md-defile" }, table)); table.append(h("tr", {}, cellules.map(x => h("th", {}, inline(x))))); }
      else table.append(h("tr", {}, cellules.map(x => h("td", {}, inline(x)))));
      continue;
    }
    table = null;
    if (/^#\s/.test(l)) { liste = null; continue; }
    if (/^#{2,4}\s/.test(l)) { liste = null; frag.push(h("h4", {}, inline(l.replace(/^#+\s/, "")))); continue; }
    const ul = l.match(/^\s*[-*]\s+(.*)/), ol = l.match(/^\s*\d+[.)]\s+(.*)/);
    if (ul || ol) {
      const t = ul ? "ul" : "ol";
      if (!liste || type !== t) { liste = h(t); type = t; frag.push(liste); }
      liste.append(h("li", {}, inline((ul || ol)[1])));
      continue;
    }
    liste = null;
    if (/^\s*>\s?/.test(l)) frag.push(h("blockquote", {}, inline(l.replace(/^\s*>\s?/, ""))));
    else if (/^\s*-{3,}\s*$/.test(l)) frag.push(h("hr"));
    else if (l.trim()) frag.push(h("p", {}, inline(l)));
  }
  return frag;
}

/* ================================================================ À valider / Portails */

function vueListe(mode) {
  const items = trier(listes[mode]());
  const portail = mode === "portail";
  const tete = portail
    ? pageTete("Portails à compléter", "Ces offres passent par un formulaire ou un portail : les fichiers sont prêts, tu postules toi-même.")
    : pageTete("À valider", "Relis chaque candidature. Rien ne part sans ton clic sur « Confirmer l'envoi ».");
  if (!items.length) return [tete, h("div", { class: "carte" }, h("div", { class: "vide" }, h("div", { class: "rond" }, ic(portail ? "portail" : "check")),
    h("h3", {}, "Tout est traité"), h("p", {}, "Les prochaines candidatures préparées par l'agent arriveront ici."),
    h("button", { class: "btn primaire", onclick: e => lancerRecherche(e.currentTarget) }, ic("etincelle"), "Lancer une recherche")))];
  if (!items.find(c => c.id === sel[mode])) sel[mode] = items[0].id;
  const c = items.find(x => x.id === sel[mode]);

  const liste = h("div", { class: "liste", role: "listbox", "aria-label": "Candidatures" }, items.map(x =>
    h("button", { class: "item" + (x.id === c.id ? " sel" : ""), role: "option", "aria-selected": String(x.id === c.id), onclick: () => { sel[mode] = x.id; rendre(); } },
      avatar(x.entreprise),
      h("div", { class: "t" }, h("b", {}, x.entreprise), h("small", {}, `${drapeau(x.pays)} ${x.ville}`),
        x.statut === "Programmée" && x.envoi_prevu_detail ? h("small", { class: "prog" }, `⏰ Programmée : ${x.envoi_prevu_detail.paris} (Paris)`) : h("small", {}, x.intitule)),
      h("div", { class: "score", style: { "--p": x.pertinence * 20 }, title: `Pertinence ${x.pertinence}/5` }, h("span", {}, x.pertinence)))));
  return [tete, h("div", { class: "maitre-detail" }, liste, detail(c, portail))];
}

function detail(c, portail) {
  const ongletsDispo = portail ? [["analyse", "Analyse"], ["lettre", "Lettre"], ["linkedin", "LinkedIn"]] : [["mail", "Mail"], ["lettre", "Lettre"], ["analyse", "Analyse"], ["linkedin", "LinkedIn"]];
  let onglet = ongletDetail[c.id] || ongletsDispo[0][0];
  if (!ongletsDispo.some(o => o[0] === onglet)) onglet = ongletsDispo[0][0];

  const br = brouillonsMail[c.id] || (brouillonsMail[c.id] = { objet: c.mail?.objet || "", corps: c.mail?.corps || "" });
  const objet = h("input", { class: "input", value: br.objet, "aria-label": "Objet du mail", oninput: e => { br.objet = e.target.value; } });
  const corps = h("textarea", { class: "input", style: { minHeight: "330px" }, "aria-label": "Texte du mail", oninput: e => { br.corps = e.target.value; } }); corps.value = br.corps;
  const nbAlertes = (c.points_attention || []).length + (c.competences_manquantes || []).length;

  const panneaux = {
    mail: () => h("div", { class: "panneau" },
      h("div", { class: "ligne-info" }, h("span", { class: "k" }, "À"), h("span", {}, h("b", {}, c.email), " · ", lienExterne(c.email_source, "adresse publiée ici ↗"))),
      h("label", { class: "champ" }, h("span", {}, "Objet"), objet),
      h("label", { class: "champ" }, h("span", {}, "Message (modifiable)"), corps),
      h("div", { class: "champ" }, h("span", {}, "Pièces jointes"), pieces(c))),
    lettre: () => h("div", { class: "panneau" },
      c.pieces_jointes[1].toLowerCase().endsWith(".pdf")
        ? h("iframe", { class: "pdf", src: "/fichier?chemin=" + encodeURIComponent(c.pieces_jointes[1]) + "#view=FitH&toolbar=0", title: "Aperçu de la lettre" })
        : ["Envoyée", "Soumise (portail)", "Rejetée"].includes(c.statut)
        ? h("p", {}, "Cette lettre est au format Word : pas d'aperçu ici, ouvre le fichier ci-dessous.")
        : h("div", { class: "alerte" }, h("b", {}, ic("alerte"), "Cette lettre est encore en Word"),
            h("p", { style: { margin: "0 0 10px" } }, "Elle ne peut pas partir tant que le PDF n'est pas créé. L'application réessaie toute seule ; tu peux aussi le lancer maintenant (jusqu'à 3 minutes si Word est lent)."),
            h("button", { class: "btn petit", onclick: e => faire(e.currentTarget, () => act(c.id, "pdf"), "PDF créé et joint") }, ic("fichier"), "Créer le PDF")),
      h("div", { style: { display: "flex", gap: "8px", flexWrap: "wrap" } }, pieces(c),
        c.lettre_docx ? h("a", { class: "pj", href: "/fichier?chemin=" + encodeURIComponent(c.lettre_docx) }, ic("fichier"), "Version Word (.docx)") : null),
      blocRetouche(c)),
    linkedin: () => panneauLinkedIn(c),
    analyse: () => h("div", { class: "panneau" },
      h("div", { class: "ligne-info" }, h("span", { class: "k" }, "Poste"), h("span", {}, c.intitule, " · ", lienExterne(c.lien, portail ? "ouvrir le portail ↗" : "voir l'offre / le site ↗"))),
      h("div", { class: "ligne-info" }, h("span", { class: "k" }, "Pourquoi"), h("span", {}, c.justification)),
      c.raison_contact ? h("div", { class: "ligne-info" }, h("span", { class: "k" }, "Raison du contact"), h("span", {}, c.raison_contact)) : null,
      h("div", { class: "ligne-info" }, h("span", { class: "k" }, "Trouvée"), h("span", {}, `${c.source || "—"} · le ${fmtDate(c.date_trouvee)}`)),
      c.date_limite ? h("div", { class: "ligne-info" }, h("span", { class: "k" }, "Date limite"), h("span", {}, fmtDate(c.date_limite))) : null,
      ficheCV(c.pays) && ficheCV("France") ? h("div", { class: "ligne-info" }, h("span", { class: "k" }, "Coût de la vie"),
        h("span", {}, "Loyer ", pillEcart(ficheCV(c.pays).prix.loyer_hors_centre / ficheCV("France").prix.loyer_hors_centre), " · courses ",
          pillEcart(rapport(ficheCV(c.pays), ficheCV("France"), PANIERS.courses)), " par rapport à la France · ", h("a", { href: "#/budget/" + encodeURIComponent(paysFr(c.pays)) }, "détails ›"))) : null,
      nbAlertes ? h("div", { class: "alerte" }, h("b", {}, ic("alerte"), "À vérifier avant d'envoyer"),
        h("ul", {}, (c.points_attention || []).map(x => h("li", {}, x)), (c.competences_manquantes || []).map(x => h("li", {}, "Absent de ton CV : " + x)))) : null,
      portail ? h("div", { class: "alerte info" }, h("b", {}, ic("portail"), "Comment postuler"), "Ouvre le portail, joins ton CV et la lettre ci-dessous, puis reviens cliquer « J'ai postulé ».") : null,
      portail ? pieces(c) : null),
  };

  const tete = h("div", { class: "detail-tete" }, avatar(c.entreprise),
    h("div", { style: { minWidth: 0 } }, h("h2", {}, c.entreprise),
      h("div", { class: "sous" }, `${drapeau(c.pays)} ${c.ville}, ${c.pays}`, h("span", { class: "pill accent" }, c.type === "spontanee" ? "Spontanée" : "Offre publiée"),
        h("span", { class: "pill" }, (c.langue || "").toUpperCase()), VISA[c.pays] ? h("span", { class: "pill warn" }, "Visa") : null)),
    h("div", { class: "droite" }, h("span", { class: "pill ok" }, `${c.pertinence}/5`), nbAlertes ? h("span", { class: "pill warn" }, ic("alerte"), `${nbAlertes} point${nbAlertes > 1 ? "s" : ""}`) : null));

  const onglets = h("div", { class: "onglets", role: "tablist" }, ongletsDispo.map(([k, lib]) =>
    h("button", { role: "tab", "aria-selected": String(k === onglet), onclick: () => { ongletDetail[c.id] = k; rendre(); } }, lib, k === "analyse" && nbAlertes ? h("span", { class: "pill warn", style: { marginLeft: "6px", height: "18px" } }, nbAlertes) : null)));

  // actions
  const ecarter = h("button", { class: "btn fantome danger", onclick: async e => {
    if (await confirmer({ titre: `Écarter ${c.entreprise} ?`, texte: "Elle ira dans Suivi › Écartées. Tu pourras la restaurer.", icone: "x", ok: "Écarter", danger: true }))
      faire(e.target.closest("button"), () => act(c.id, "rejeter"), "Candidature écartée");
  } }, ic("x"), "Écarter");
  let actions;
  if (portail) {
    const fait = h("button", { class: "btn primaire", onclick: async e => {
      if (await confirmer({ titre: "Tu as postulé ?", texte: "La candidature passera dans le suivi avec la date d'aujourd'hui.", lignes: [["Entreprise", c.entreprise], ["Poste", c.intitule]], ok: "Oui, j'ai postulé", icone: "check" }))
        faire(e.target.closest("button"), () => act(c.id, "marquer_envoyee"), "Bravo, candidature enregistrée");
    } }, ic("check"), "J'ai postulé");
    actions = [ecarter, h("span", { class: "espace" }), lienExterne(c.lien, ic("portail"), "Ouvrir le portail"), fait];
    actions[2].className = "btn";
  } else {
    const sauver = h("button", { class: "btn", onclick: e => faire(e.currentTarget, () => act(c.id, "enregistrer", { objet: br.objet, corps: br.corps }).then(r => { delete brouillonsMail[c.id]; return r; }), "Modifications enregistrées") }, "Enregistrer");
    const gmail = h("button", { class: "btn", title: "Ouvre le mail tout prêt dans ta messagerie web et le dossier des pièces jointes (à joindre à la main)", onclick: async () => {
      const fen = window.open("about:blank", "_blank");
      try {
        const r = await act(c.id, "brouillon", { objet: br.objet, corps: br.corps });
        if (fen) fen.location = r.url; else window.open(r.url, "_blank", "noopener");
        act(c.id, "pieces").catch(() => {});
      } catch (e) { if (fen) fen.close(); toast(e.message, true); }
    } }, ic("courrier"), MSG().fournisseur === "gmail" ? "Préparer dans Gmail" : "Préparer dans Outlook");
    const manuel = h("button", { class: "btn", onclick: async e => {
      if (await confirmer({ titre: "Marquer comme envoyée ?", texte: "Seulement si tu l'as envoyée toi-même depuis ta messagerie, avec le CV et la lettre.", ok: "Oui, envoyée", icone: "check" }))
        faire(e.target.closest("button"), () => act(c.id, "marquer_envoyee"), "Marquée comme envoyée");
    } }, "Envoyée à la main");
    const cr = c.creneau;
    const envoyer = h("button", { class: "btn primaire", disabled: E.smtp_pret ? null : true, title: E.smtp_pret ? null : "Connecte ta messagerie dans Réglages", onclick: async e => {
      const b = e.target.closest("button");
      const ok = await confirmer({
        titre: "Confirmer l'envoi", icone: "valider", ok: "Envoyer maintenant",
        secondaire: cr ? "Programmer" : null,
        texte: cr ? "Envoie maintenant, ou programme l'envoi au meilleur moment pour le recruteur (mardi à jeudi, en matinée chez lui). Vérifie une dernière fois :" : `Ce mail part immédiatement depuis ${E.adresse || "ta messagerie"}. Vérifie une dernière fois :`,
        lignes: [["À", c.email], ["De", E.adresse], ["Objet", br.objet], ["Pièces jointes", c.pieces_jointes.map(nomFichier).join(" · ")],
          ...(cr ? [["Programmé pour", cr.meme_heure ? cr.local : `${cr.local} sur place, soit ${cr.paris} à Paris`]] : []),
          ["Aujourd'hui", `${E.envoyes_aujourdhui + 1}ᵉ envoi sur ${E.plafond} max`]],
      });
      if (ok === "secondaire") faire(b, () => act(c.id, "programmer", { objet: br.objet, corps: br.corps }).then(r => { delete brouillonsMail[c.id]; return r; }), `Envoi programmé : ${cr.paris} (heure de Paris) ⏰`);
      else if (ok) faire(b, () => act(c.id, "envoyer", { objet: br.objet, corps: br.corps }), `Candidature envoyée à ${c.entreprise} ✈️`);
    } }, ic("valider"), "Confirmer l'envoi");
    if (c.statut === "Programmée") {
      const d = c.envoi_prevu_detail || {};
      const annuler = h("button", { class: "btn", onclick: e => faire(e.currentTarget, () => act(c.id, "deprogrammer"), "Programmation annulée") }, ic("x"), "Annuler la programmation");
      const maintenant = h("button", { class: "btn primaire", onclick: async e => {
        const b = e.target.closest("button");
        if (await confirmer({ titre: "Envoyer maintenant ?", texte: "Le mail part tout de suite au lieu de l'heure prévue.", ok: "Envoyer maintenant", lignes: [["À", c.email], ["Objet", c.mail.objet]] }))
          faire(b, () => act(c.id, "envoyer", {}), `Candidature envoyée à ${c.entreprise} ✈️`);
      } }, ic("valider"), "Envoyer maintenant");
      actions = [h("div", { class: "programme" }, ic("calendrier"), h("div", {}, h("b", {}, `Envoi programmé ${d.meme_heure ? d.local : `${d.local} sur place (${d.paris} à Paris)`}`),
        h("small", {}, "Ton Mac doit être allumé à cette heure. S'il est en veille, le mail part au réveil, ou l'envoi est reporté si le retard dépasse 6 h."))),
        h("span", { class: "espace" }), annuler, maintenant];
    } else actions = [ecarter, h("span", { class: "espace" }), E.smtp_pret ? null : manuel, gmail, sauver, envoyer];
  }

  return h("article", { class: "carte detail" }, tete, onglets, panneaux[onglet](), h("div", { class: "barre-actions" }, actions));
}

function blocRetouche(c) {
  if (c.statut === "Programmée") return h("p", { class: "suggestion" }, "Annule la programmation pour retoucher la lettre.");
  const ta = h("textarea", { class: "input", style: { minHeight: "80px" }, placeholder: "Ex. Plus court. Parle davantage de ma supervision SCADA. Ton plus direct. Corrige le nom du destinataire…" });
  return h("div", { class: "retouche" }, h("b", {}, ic("etincelle"), "Retoucher la lettre avec Claude"),
    h("small", {}, "Dis ce que tu veux changer. Claude régénère la lettre (une page, rien d'inventé) et, si besoin, le mail. Tu revérifies ici avant d'envoyer."),
    ta, h("div", {}, h("button", { class: "btn", onclick: e => lancerClaude(e.currentTarget, `/api/${encodeURIComponent(c.id)}/retoucher`, "Retouche demandée", "La nouvelle lettre remplacera l'aperçu ci-dessus.", { consigne: ta.value }) }, ic("etincelle"), "Demander la retouche")));
}

function pieces(c) {
  return h("div", { class: "pjs" }, c.pieces_jointes.map(p => h("a", { class: "pj", href: "/fichier?chemin=" + encodeURIComponent(p), target: "_blank" }, ic("fichier"), nomFichier(p))));
}

/* ================================================================ relances */

function texteRelance(c) {
  const st = E.profil.stage;
  const en = c.langue !== "fr";
  const envoi = fmtDate(c.date_envoi, en ? "en" : "fr");
  if (!en) return `Bonjour,\n\nJe me permets de revenir vers vous au sujet de ma candidature du ${envoi} pour un stage au sein de votre équipe, du ${fmtDate(st.debut)} au ${fmtDate(st.fin)}. Je reste très intéressé par ${c.entreprise} et me tiens à votre disposition pour tout complément d'information.\n\nJe vous remercie par avance de votre attention.\n\nBien cordialement,\n${nomComplet()}`;
  return `Dear Sir or Madam,\n\nI hope you are well. I am following up on my email of ${envoi} regarding a possible internship within your team from ${fmtDate(st.debut, "en")} to ${fmtDate(st.fin, "en")}. I remain very interested in ${c.entreprise} and would be glad to share any further information.\n\nThank you for your time and consideration.\n\nKind regards,\n${nomComplet()}`;
}

function vueRelances() {
  const items = listes.relances();
  const tete = pageTete("Relances", "Une seule relance, 7 jours après l'envoi, dans le même fil de discussion. Vérifie d'abord ta boîte : toute réponse annule la relance.");
  if (!items.length) return [tete, h("div", { class: "carte" }, h("div", { class: "vide" }, h("div", { class: "rond" }, ic("relance")), h("h3", {}, "Aucune relance à faire"), h("p", {}, "Les candidatures sans réponse apparaîtront ici 7 jours après leur envoi.")))];
  return [tete, h("div", { style: { display: "grid", gap: "14px" } }, items.map(c => {
    const corps = h("textarea", { class: "input", style: { minHeight: "200px" } }); corps.value = texteRelance(c);
    const rep = selectReponse(c);
    const env = h("button", { class: "btn primaire", disabled: E.smtp_pret ? null : true, onclick: async e => {
      if (await confirmer({ titre: "Confirmer la relance", icone: "relance", ok: "Envoyer la relance", lignes: [["À", c.email], ["Objet", "Re: " + (c.mail?.objet || "")], ["Format", "Réponse dans le même fil, sans pièce jointe"]] }))
        faire(e.target.closest("button"), () => act(c.id, "relancer", { corps: corps.value }), "Relance envoyée");
    } }, ic("relance"), "Confirmer la relance");
    return h("article", { class: "carte" },
      h("div", { class: "detail-tete", style: { paddingBottom: "4px" } }, avatar(c.entreprise),
        h("div", {}, h("h2", { style: { fontSize: "17px" } }, c.entreprise), h("div", { class: "sous" }, `Envoyée le ${fmtDate(c.date_envoi)} · ${c.email}`))),
      h("div", { class: "panneau" }, h("label", { class: "champ" }, h("span", {}, "Relance (modifiable)"), corps)),
      h("div", { class: "barre-actions" }, h("span", { style: { fontSize: "13px", color: "var(--muted)" } }, "Réponse reçue ?"), rep, h("span", { class: "espace" }), env));
  }))];
}

/* Réponse polie à un refus : garde la porte ouverte, sans rien promettre ni inventer. */
function salutationReponse(r) {
  // « Grafl, Carmen » ou « Carmen Grafl » : nom utilisé seulement si l'adresse confirme que c'est une personne.
  const brut = (r?.de_nom || "").replace(/["']/g, "").trim();
  const nom = /^[^,]+,[^,]+$/.test(brut) ? brut.split(",").reverse().map(x => x.trim()).join(" ") : brut;
  const simple = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  const local = simple((r?.de || "").split("@")[0]), mots = nom.split(/\s+/).filter(m => /^\p{L}[\p{L}-]+$/u.test(m));
  const personne = mots.length >= 2 && mots.length <= 3 && nom.split(/\s+/).length === mots.length
    && local.split(/[._-]+/).length >= 2 && [mots[0], mots[mots.length - 1]].every(m => local.split(/[._-]+/).includes(simple(m)));
  return personne ? `Dear ${nom},` : "Dear Sir or Madam,";
}

function texteRefus(c, r) {
  const st = E.profil.stage;
  const quoi = c.type === "spontanee" ? "for an internship" : `for the ${c.intitule} position`;
  return `${salutationReponse(r)}\n\nThank you for your reply and for taking the time to consider my application ${quoi}. I am disappointed, of course, but I understand your decision.\n\nI remain interested in ${c.entreprise}. If an internship becomes available between ${fmtDate(st.debut, "en")} and ${fmtDate(st.fin, "en")}, I would be glad to hear from you.\n\nThank you again, and I wish you and your team all the best.\n\nKind regards,\n${nomComplet()}`;
}

const brouillonsRefus = new Map();   // texte en cours de modification, gardé quand la page se redessine

function blocRefus(r) {
  const c = C().find(x => x.id === r.candidature_id);
  if (!c) return null;
  if (r.repondu_le) return h("div", { class: "alerte info" }, h("b", {}, ic("check"), `Réponse envoyée le ${fmtDateHeure(r.repondu_le)}`), h("div", { style: { whiteSpace: "pre-wrap" } }, r.reponse_envoyee || ""));
  if (c.refus_repondu_le) return null;
  if (!r.repondre_a) return h("div", { class: "alerte info" }, h("b", {}, ic("courrier"), "Pas de réponse possible"), "L'entreprise a écrit depuis une adresse automatique (« no-reply »).");
  const ta = h("textarea", { class: "input", style: { minHeight: "250px" }, oninput: () => brouillonsRefus.set(r.id, ta.value) });
  ta.value = brouillonsRefus.get(r.id) ?? texteRefus(c, r);
  const envoyer = h("button", { class: "btn primaire", onclick: async e => {
    const res = await faire(e.currentTarget, () => api(`/api/reponses/${encodeURIComponent(r.id)}/repondre`, { corps: ta.value }), `Réponse envoyée à ${c.entreprise}`);
    if (res) brouillonsRefus.delete(r.id);
  } }, ic("courrier"), r.classement === "Refus" ? "Envoyer la réponse" : "C'est un refus : envoyer la réponse");
  const copier = h("button", { class: "btn", onclick: () => navigator.clipboard.writeText(ta.value).then(() => toast("Copié : colle-le dans ta réponse"), () => toast("Copie impossible : sélectionne le texte à la main.", true)) }, ic("fichier"), "Copier");
  return h("div", { class: "champ" }, h("span", {}, "Réponse prête (modifiable)"),
    h("small", { style: { color: "var(--muted)" } }, `À ${r.repondre_a}, dans le même fil, sans pièce jointe. Elle part dès que tu cliques.`), ta,
    h("div", { style: { display: "flex", gap: "8px", flexWrap: "wrap" } }, E.smtp_pret ? envoyer : null, copier));
}

async function proposerReponseRefus(c) {
  // Refus noté à la main : le message n'est pas dans l'app, on donne le texte à coller dans sa messagerie.
  if (R_().some(r => r.candidature_id === c.id && r.classement === "Refus")) return;
  const texte = texteRefus(c);
  if (await confirmer({ titre: `Répondre au refus de ${c.entreprise}`, icone: "courrier", ok: "Copier la réponse",
    texte: h("span", { style: { whiteSpace: "pre-wrap", display: "block", textAlign: "left" } }, texte) }))
    navigator.clipboard.writeText(texte).then(() => toast("Copié : réponds au mail de l'entreprise et colle-le"), () => toast("Copie impossible : recopie-le à la main.", true));
}

function selectReponse(c) {
  const s = h("select", { class: "input", style: { width: "auto", height: "34px" }, "aria-label": "Réponse reçue" },
    REPONSES.map(r => h("option", { value: r, selected: r === c.reponse ? true : null }, r === "Aucune" ? "Pas de réponse" : r)));
  s.onchange = async () => {
    const v = s.value, ok = await faire(s, () => act(c.id, "reponse", { reponse: v }), "Réponse enregistrée");
    if (ok && v === "Refus") proposerReponseRefus(c);
  };
  return s;
}

/* ================================================================ réponses reçues */

function lienGmail(r) {
  if (r.lien) return r.lien;
  if (MSG().fournisseur === "microsoft") return "https://outlook.office.com/mail/inbox";
  return "https://mail.google.com/mail/u/0/#search/" + encodeURIComponent("rfc822msgid:" + r.message_id.replace(/^<|>$/g, ""));
}

async function validerReponse(btn, r, classement) {
  const res = await faire(btn, () => api(`/api/reponses/${encodeURIComponent(r.id)}/valider`, { classement }), null);
  if (!res) return;
  const c = res.candidature;
  if (classement === "Entretien" || classement === "Test") {
    sel.entretiens = c.id; ongletDetail[c.id] = "prep";
    const ok = await confirmer({
      titre: `${c.entreprise} : ${classement === "Test" ? "un test" : "un entretien"} ! 🎉`, icone: "etincelle", ok: "Préparer maintenant",
      texte: "Je peux préparer ton dossier tout de suite : fiche entreprise, questions probables en anglais, réponses tirées de ton CV, questions à poser. Sinon, il sera prêt après la recherche automatique de 8 h.",
    });
    location.hash = "#/entretiens";
    if (ok) await lancerClaude(null, `/api/${encodeURIComponent(c.id)}/preparer`, "Préparation d'entretien demandée", "Le dossier apparaîtra dans l'onglet Entretiens.");
  } else if (classement === "Offre") {
    sel.entretiens = c.id; ongletDetail[c.id] = "plan";
    const ok = await confirmer({
      titre: `Une offre de ${c.entreprise} ! 🎉`, icone: "valise", ok: "Préparer mon départ",
      texte: `Je peux préparer ton plan de départ tout de suite : combien d'argent prévoir, des logements près de l'entreprise pour tes dates, et les trajets depuis ${villeDepart()}. Rien n'est réservé ni payé. Sinon, il sera prêt après la recherche automatique de 8 h.`,
    });
    location.hash = "#/entretiens";
    if (ok) await lancerClaude(null, `/api/${encodeURIComponent(c.id)}/plan`, "Plan de départ demandé", "Il apparaîtra dans Entretiens › Plan de départ.");
  } else toast(classement === "Refus" ? "Noté. Une réponse polie reste prête dans « Traitées »." : "Réponse enregistrée");
}

function carteMessage(r, { compact = false } = {}) {
  const ouvert = msgOuverts.has(r.id);
  const long = (r.corps || "").length > 600;
  const prop = r.classement || r.classement_auto;
  const tete = h("div", { class: "msg-tete" }, compact ? null : avatar(r.entreprise),
    h("div", { style: { minWidth: 0, flex: 1 } },
      h("div", { class: "msg-ligne" }, h("b", {}, compact ? (r.de_nom || r.de) : r.entreprise),
        r.statut === "nouvelle" ? h("span", { class: "pill accent" }, "Nouveau") : null,
        r.classement ? h("span", { class: "pill " + (TON_REPONSE[r.classement] || "") }, LIB_REPONSE[r.classement]) : null,
        r.statut === "ignorée" ? h("span", { class: "pill" }, "Pas une réponse") : null,
        h("span", { class: "msg-date" }, fmtDateHeure(r.date))),
      h("div", { class: "msg-objet" }, r.objet || "(sans objet)"),
      compact ? null : h("small", { class: "msg-de" }, `${r.de_nom ? r.de_nom + " · " : ""}${r.de}`)));
  const corps = h("div", { class: "msg-corps" + (ouvert || !long ? " ouvert" : "") }, r.corps || "(message vide : ouvre-le dans ta messagerie)");
  const lire = long ? h("button", { class: "btn petit fantome", onclick: () => { ouvert ? msgOuverts.delete(r.id) : msgOuverts.add(r.id); rendre(); } }, ouvert ? "Réduire" : "Lire tout") : null;
  const pjs = r.pieces?.length ? h("div", { class: "pjs" }, r.pieces.map(p => h("span", { class: "pj" }, ic("fichier"), p))) : null;
  const gmail = h("a", { class: "btn petit", href: lienGmail(r), target: "_blank", rel: "noopener noreferrer" }, ic("courrier"), MSG().fournisseur === "microsoft" ? "Ouvrir dans Outlook" : "Ouvrir dans Gmail");

  let actions, refus = null;
  if (r.statut === "traitée" && r.classement === "Refus" && !compact) refus = blocRefus(r);
  if (r.statut === "nouvelle") {
    const choix = h("select", { class: "input", style: { width: "auto", height: "34px" }, "aria-label": "Classement" },
      REPONSES.slice(1).map(x => h("option", { value: x, selected: x === (prop || "Entretien") ? true : null }, LIB_REPONSE[x])));
    const valider = h("button", { class: "btn petit primaire", onclick: e => validerReponse(e.currentTarget, r, choix.value) });
    refus = compact ? null : blocRefus(r);
    const majRefus = () => {
      const oui = choix.value === "Refus" && !!refus;
      if (refus) refus.style.display = oui ? "" : "none";
      valider.className = "btn petit" + (oui ? "" : " primaire");
      valider.replaceChildren(ic("check"), oui ? "Valider sans répondre" : "Valider");
    };
    choix.onchange = majRefus; majRefus();
    actions = [
      h("span", { class: "suggestion" }, ic("etincelle"), prop ? `Proposé : ${LIB_REPONSE[prop]} (${r.raison})` : "À lire : je n'ai pas su le classer"),
      h("span", { class: "espace" }),
      h("button", { class: "btn petit fantome", title: "Ce n'est pas une réponse à ta candidature", onclick: e => faire(e.currentTarget, () => api(`/api/reponses/${encodeURIComponent(r.id)}/ignorer`), "Message mis de côté") }, "Pas une réponse"),
      gmail, choix,
      valider];
  } else {
    actions = [r.auto ? h("span", { class: "suggestion" }, "Classé automatiquement (accusé de réception)") : null, h("span", { class: "espace" }), gmail,
      h("button", { class: "btn petit fantome", onclick: e => faire(e.currentTarget, () => api(`/api/reponses/${encodeURIComponent(r.id)}/rouvrir`), "Message remis à traiter") }, ic("annuler"), "Reclasser")];
  }
  return h("article", { class: "carte msg" + (r.statut === "nouvelle" ? " nouveau" : "") }, tete, corps, lire, pjs, refus, h("div", { class: "msg-actions" }, actions));
}

function bandeauBoite() {
  if (!E.smtp_pret) return h("div", { class: "alerte info" }, h("b", {}, ic("cle"), "Aucune messagerie connectée"),
    "Connecte ta messagerie dans Réglages : l'app relira alors ta boîte toutes les 15 minutes, en lecture seule, et rangera ici les réponses des entreprises.");
  const b = E.boite || {};
  const releve = h("button", { class: "btn petit", onclick: async e => {
    const r = await faire(e.currentTarget, () => api("/api/boite/relever"), null);
    if (r) toast(r.nouveaux ? `${r.nouveaux} nouveau${r.nouveaux > 1 ? "x" : ""} message${r.nouveaux > 1 ? "s" : ""}` : (r.boite?.erreur || "Aucun nouveau message"), !!r.boite?.erreur);
  } }, ic("relance"), "Relever maintenant");
  return h("div", { class: "carte bandeau-boite" }, h("span", { class: "point " + (b.erreur ? "off" : "on") }),
    h("div", {}, h("b", {}, b.erreur ? "La relève a échoué" : `Boîte relue toutes les ${b.intervalle_min || 15} min`),
      h("small", {}, b.erreur ? b.erreur : `Dernière relève ${ilYa(b.derniere_releve)}. Seuls les messages liés à tes candidatures sont gardés.`)), releve);
}

function vueReponses() {
  const tout = R_().slice().sort((a, b) => (b.date > a.date ? 1 : -1));
  const filtres = { a_traiter: r => r.statut === "nouvelle", traitees: r => r.statut === "traitée", ecartes: r => r.statut === "ignorée" };
  const n = k => tout.filter(filtres[k]).length;
  const seg = h("div", { class: "segment", role: "group", "aria-label": "Filtre" }, [["a_traiter", "À traiter"], ["traitees", "Traitées"], ["ecartes", "Mis de côté"]].map(([k, l]) =>
    h("button", { "aria-pressed": String(k === filtreRep), onclick: () => { filtreRep = k; rendre(); } }, l, n(k) ? ` · ${n(k)}` : "")));
  const items = tout.filter(filtres[filtreRep]);
  const vide = h("div", { class: "carte" }, h("div", { class: "vide" }, h("div", { class: "rond" }, ic("boite")),
    h("h3", {}, filtreRep === "a_traiter" ? "Aucune réponse à traiter" : "Rien ici"),
    h("p", {}, filtreRep === "a_traiter" ? "Quand une entreprise répond à une candidature envoyée, son message arrive ici avec un classement proposé." : "")));
  return [pageTete("Réponses", "Les réponses des entreprises, repérées dans ta boîte mail. Vérifie le classement proposé puis valide.", seg),
    bandeauBoite(), h("div", { class: "msgs" }, items.length ? items.map(r => carteMessage(r)) : vide)];
}

/* ================================================================ entretiens & offres */

function textePreparation(c) { return texteFichier(c.preparation); }
function texteFichier(k) {
  if (!k) return null;
  if (!(k in prepCache)) {
    prepCache[k] = null;
    fetch("/fichier?chemin=" + encodeURIComponent(k), { cache: "no-store" }).then(r => r.ok ? r.text() : "").then(t => { prepCache[k] = t; if (route() === "entretiens") rendre(); });
  }
  return prepCache[k];
}

function checklistDepart(c) {
  const p = paysFr(c.pays);
  const europe = !VISA[p] && p in DRAPEAU;
  const visa = { "États-Unis": "Un stage demande un visa J-1 : il faut un organisme sponsor qui délivre le formulaire DS-2019, puis un rendez-vous à l'ambassade. Compte 2 à 3 mois. L'ESTA ne permet pas de faire un stage.",
    "Royaume-Uni": "Un stage demande un visa de travail temporaire (programme « Government Authorised Exchange ») obtenu avec un organisme sponsor agréé. La simple autorisation de voyage (ETA) ne suffit pas. Compte plusieurs semaines." }[p]
    || "Vérifie sur le site de l'ambassade quel visa permet un stage, et demande à l'entreprise si elle s'en occupe. Lance la démarche dès l'offre signée.";
  return [
    ["Accepter l'offre", [
      ["accepter", "Accepter par écrit", "Réponds par mail pour accepter et remercier. Demande une lettre d'offre ou un contrat avec les dates, les horaires et la gratification."],
      ["autres", "Prévenir les autres entreprises", "Retire poliment tes candidatures en cours : ça laisse une bonne image."]]],
    ["École & alternance", [
      ["convention", "Convention de stage", `À faire signer par l'entreprise, ${ecole()} et toi avant le départ.`],
      CAND().alternance ? ["spie", "Accord de ton employeur et du CFA", `Tu es en alternance (${CAND().alternance}) : la mobilité à l'étranger se prévoit avec ton employeur et ton CFA (contrat mis en veille ou mise à disposition). Préviens-les tôt.`] : null,
      ["bourses", "Demander les aides à la mobilité", europe ? "Erasmus+ stage et aides régionales : renseigne-toi auprès du service relations internationales de ton école." : "Aides de la Région ou de l'école : renseigne-toi auprès du service relations internationales de ton école."]].filter(Boolean)],
    ["Papiers", [
      ["identite", europe ? "Carte d'identité ou passeport valide" : "Passeport valide", europe ? "Valable pendant tout le séjour." : "Souvent exigé valable au moins 6 mois après ton retour."],
      europe ? null : ["visa", `Visa pour ${p}`, visa],
      ["ariane", "S'inscrire sur Ariane", "Service gratuit de France Diplomatie : l'ambassade peut te joindre en cas de crise."]].filter(Boolean)],
    ["Santé & assurances", [
      europe ? ["ceam", "Carte européenne d'assurance maladie", "À commander sur ameli.fr au moins 2 semaines avant le départ."]
        : ["sante", "Assurance santé internationale", "La Sécurité sociale couvre mal hors d'Europe (aux États-Unis, les soins coûtent très cher). Vérifie ce que proposent ton école et l'entreprise."],
      ["rc", "Responsabilité civile et rapatriement", "Souvent exigées par la convention : vérifie ton assurance actuelle et celle de ta carte bancaire."]]],
    ["Vie sur place", [
      ["logement", "Trouver un logement", "Demande à l'entreprise si elle aide (contacts, anciens stagiaires). Méfie-toi des annonces qui demandent de payer avant la visite."],
      ["voyage", "Réserver le voyage", "Arrive un ou deux jours avant le début."],
      ["budget", "Faire le budget", "Gratification, loyer, transport, nourriture : fais le calcul avant de signer."],
      ["banque", "Carte bancaire sans frais à l'étranger", ""],
      ["telephone", "Téléphone sur place", europe ? "Dans l'UE, en Norvège et en Islande, ton forfait marche comme en France. Vérifie pour la Suisse." : "Prends une eSIM ou une carte SIM locale."]]],
  ];
}

function panneauPreparation(c) {
  const prep = c.preparation ? textePreparation(c) : null;
  const preparer = (lib, cls = "btn") => h("button", { class: cls, onclick: e => lancerClaude(e.currentTarget, `/api/${encodeURIComponent(c.id)}/preparer`, "Préparation d'entretien demandée", "Le dossier apparaîtra ici.") }, ic("etincelle"), lib);
  const simuler = h("button", { class: c.preparation ? "btn primaire" : "btn", onclick: e => lancerClaude(e.currentTarget, `/api/${encodeURIComponent(c.id)}/simuler`, "Entraînement prêt", "Claude jouera le recruteur, en anglais simple, puis te fera un retour.") }, ic("micro"), "S'entraîner avec Claude");
  if (!c.preparation) return h("div", { class: "panneau" },
    h("div", { class: "vide", style: { padding: "36px 10px" } }, h("div", { class: "rond" }, ic("etincelle")), h("h3", {}, "Dossier de préparation pas encore prêt"),
      h("p", {}, "Fiche entreprise, questions probables en anglais, réponses tirées de ton CV, présentation d'une minute, questions à poser. Il se prépare automatiquement à la recherche de 8 h, ou tout de suite :"),
      h("div", { style: { display: "flex", gap: "8px", justifyContent: "center", flexWrap: "wrap" } }, preparer("Préparer maintenant", "btn primaire"), simuler)));
  return h("div", { class: "panneau" },
    h("div", { style: { display: "flex", gap: "8px", flexWrap: "wrap" } }, simuler, preparer("Refaire le dossier"),
      h("a", { class: "btn", href: "/fichier?chemin=" + encodeURIComponent(c.preparation), target: "_blank" }, ic("fichier"), "Ouvrir le fichier")),
    prep === null ? h("p", { style: { color: "var(--muted)" } }, "Chargement…") : h("div", { class: "doc" }, markdown(prep)));
}

function panneauPlan(c) {
  const lienBudget = h("a", { class: "btn", href: "#/budget/" + encodeURIComponent(paysFr(c.pays)) }, ic("euro"), "Coût de la vie et budget");
  const lancer = (lib, cls = "btn") => h("button", { class: cls, onclick: e => lancerClaude(e.currentTarget, `/api/${encodeURIComponent(c.id)}/plan`, "Plan de départ demandé", "Il apparaîtra ici.") }, ic("valise"), lib);
  if (!c.plan_depart) return h("div", { class: "panneau" },
    h("div", { class: "vide", style: { padding: "36px 10px" } }, h("div", { class: "rond" }, ic("valise")), h("h3", {}, "Ton plan de départ"),
      h("p", {}, `Claude calcule combien d'argent prévoir (et combien avancer avant de partir), cherche des logements près de ${c.entreprise} pour tes dates, et compare les trajets depuis ${villeDepart()}. Il ne réserve et ne paie rien. Sinon, le plan se prépare automatiquement à la recherche de 8 h.`),
      h("div", { style: { display: "flex", gap: "8px", justifyContent: "center", flexWrap: "wrap" } }, lancer("Préparer mon départ", "btn primaire"), lienBudget)));
  const t = texteFichier(c.plan_depart);
  return h("div", { class: "panneau" },
    h("div", { style: { display: "flex", gap: "8px", flexWrap: "wrap" } }, lienBudget, lancer("Refaire le plan"),
      h("a", { class: "btn", href: "/fichier?chemin=" + encodeURIComponent(c.plan_depart), target: "_blank" }, ic("fichier"), "Ouvrir le fichier")),
    t === null ? h("p", { style: { color: "var(--muted)" } }, "Chargement…") : h("div", { class: "doc" }, markdown(t)));
}

function panneauRdv(c) {
  const e = c.entretien;
  const f = { date: e?.date || "", heure: e?.heure || "", fuseau: e?.fuseau || FUSEAU_PAYS[paysFr(c.pays)] || "Europe/Paris", duree: e?.duree || 45,
    format: e?.format || "Visio", lien: e?.lien || "", interlocuteur: e?.interlocuteur || "", notes: e?.notes || "" };
  const champ = (lib, el) => h("label", { class: "champ" }, h("span", {}, lib), el);
  const inp = (k, attrs = {}) => h("input", { class: "input", value: f[k], oninput: ev => { f[k] = ev.target.value; }, ...attrs });
  const fuseau = h("select", { class: "input", onchange: ev => { f.fuseau = ev.target.value; } },
    (FUSEAUX.some(x => x[0] === f.fuseau) ? FUSEAUX : [[f.fuseau, f.fuseau], ...FUSEAUX]).map(([v, l]) => h("option", { value: v, selected: v === f.fuseau ? true : null }, l)));
  const format = h("select", { class: "input", onchange: ev => { f.format = ev.target.value; } },
    ["Visio", "Appel téléphonique", "Sur place", "Test en ligne"].map(v => h("option", { value: v, selected: v === f.format ? true : null }, v)));
  const notes = h("textarea", { class: "input", style: { minHeight: "70px" }, placeholder: "Ce que le recruteur a demandé de préparer, documents à avoir…", oninput: ev => { f.notes = ev.target.value; } }); notes.value = f.notes;
  const enregistrer = h("button", { class: "btn primaire", onclick: ev => faire(ev.currentTarget, () => act(c.id, "entretien", f), "Rendez-vous enregistré") }, ic("check"), e ? "Mettre à jour" : "Enregistrer le rendez-vous");

  let resume = null;
  if (e) {
    const jours = Math.ceil((new Date(e.debut_utc.replace("Z", ":00Z")) - Date.now()) / JOUR);
    const local = e.fuseau !== "Europe/Paris" && e.heure !== e.paris.slice(11, 16) ? ` · ${e.heure} sur place (${(FUSEAUX.find(x => x[0] === e.fuseau) || [, e.fuseau])[1].split(" (")[0]})` : "";
    resume = h("div", { class: "rdv" },
      h("div", { class: "rdv-date" }, h("b", {}, new Date(e.paris).toLocaleDateString("fr-FR", { day: "numeric" })), h("span", {}, new Date(e.paris).toLocaleDateString("fr-FR", { month: "short" }))),
      h("div", { style: { flex: "1 1 220px", minWidth: 0 } },
        h("b", {}, `${e.format} · ${new Date(e.paris).toLocaleDateString("fr-FR", { weekday: "long" })} à ${e.paris.slice(11, 16)} (heure de Paris)`),
        h("small", {}, `${e.duree} min${local}${e.interlocuteur ? " · avec " + e.interlocuteur : ""}`),
        h("small", {}, jours > 1 ? `Dans ${jours} jours` : jours === 1 ? "Demain" : jours === 0 ? "Aujourd'hui" : "Passé")),
      h("div", { style: { display: "flex", gap: "8px", flexWrap: "wrap" } },
        e.lien ? lienExterne(e.lien, ic("video"), "Rejoindre") : null,
        h("a", { class: "btn", href: `/api/${encodeURIComponent(c.id)}/entretien.ics`, download: "" }, ic("telecharger"), "Ajouter au calendrier")));
    const a = resume.querySelector("a[target]"); if (a) a.className = "btn";
  }
  return h("div", { class: "panneau" }, resume,
    h("div", { class: "grille-form" },
      champ("Date", inp("date", { type: "date" })), champ("Heure (indiquée par l'entreprise)", inp("heure", { type: "time" })),
      champ("Fuseau horaire de cette heure", fuseau), champ("Durée (minutes)", inp("duree", { type: "number", min: 10, max: 240, step: 5 })),
      champ("Format", format), champ("Avec qui", inp("interlocuteur", { placeholder: "Nom et poste, si connus" }))),
    champ("Lien de la visio", inp("lien", { placeholder: "https://teams.microsoft.com/…" })),
    champ("Notes", notes),
    h("div", { style: { display: "flex", gap: "8px" } }, enregistrer,
      e ? h("button", { class: "btn fantome danger", onclick: ev => faire(ev.currentTarget, () => act(c.id, "entretien", { effacer: true }), "Rendez-vous effacé") }, "Effacer") : null));
}

function panneauEchanges(c) {
  const msgs = messagesDe(c.id);
  return h("div", { class: "panneau" },
    c.date_envoi ? h("div", { class: "envoye" }, ic("valider"), h("div", {}, h("b", {}, c.mode === "mail" ? `Candidature envoyée à ${c.email}` : "Candidature déposée sur le portail"),
      h("small", {}, `${fmtDate(c.date_envoi)}${c.mail?.objet ? " · " + c.mail.objet : ""}${c.date_relance ? " · relancée le " + fmtCourt(c.date_relance) : ""}`))) : null,
    msgs.length ? msgs.map(r => carteMessage(r, { compact: true }))
      : h("p", { style: { color: "var(--muted)", margin: 0 } }, "Aucun message rangé pour cette candidature. La réponse a peut-être été notée à la main."),
    h("div", { style: { display: "flex", gap: "8px", alignItems: "center" } }, h("span", { style: { fontSize: "13px", color: "var(--muted)" } }, "Étape actuelle :"), selectReponse(c)));
}

function panneauDepart(c) {
  const fait = c.checklist || {};
  const groupes = checklistDepart(c);
  const tous = groupes.flatMap(g => g[1]);
  const n = tous.filter(x => fait[x[0]]).length;
  return h("div", { class: "panneau" },
    h("div", { class: "progression" }, h("div", { class: "haut" }, h("b", {}, `Préparatifs : ${n}/${tous.length}`), h("a", { href: "#/budget/" + encodeURIComponent(paysFr(c.pays)) }, `${drapeau(c.pays)} Coût de la vie : ${c.pays} ›`)),
      h("div", { class: "barre" }, h("i", { style: { width: (100 * n / tous.length) + "%" } }))),
    groupes.map(([titre, items]) => h("div", { class: "check-groupe" }, h("h4", {}, titre),
      items.map(([id, lib, det]) => h("button", { class: "check-item", role: "checkbox", "aria-checked": String(!!fait[id]),
        onclick: ev => faire(ev.currentTarget, () => act(c.id, "checklist", { item: id, fait: !fait[id] }), null) },
        h("span", { class: "case" }, ic("check")), h("span", {}, h("b", {}, lib), det ? h("small", {}, det) : null))))),
    h("p", { style: { color: "var(--muted)", fontSize: "12.5px", margin: 0 } }, "Les règles de visa et d'aides changent : vérifie chaque point auprès de ton école, de l'ambassade ou de l'organisme concerné."));
}

function vueEntretiens() {
  const tete = pageTete("Entretiens & offres", "Prépare chaque échange, note le rendez-vous, et organise ton départ quand une offre arrive.");
  const ordre = c => c.entretien?.debut_utc || c.date_reponse || "";
  const items = listes.entretiens().sort((a, b) => (a.reponse === "Offre") - (b.reponse === "Offre") || (ordre(a) > ordre(b) ? 1 : -1));
  if (!items.length) return [tete, h("div", { class: "carte" }, h("div", { class: "vide" }, h("div", { class: "rond" }, ic("calendrier")),
    h("h3", {}, "Pas encore d'entretien"),
    h("p", {}, "Quand une entreprise propose un entretien ou un test, valide sa réponse dans l'onglet Réponses : le dossier de préparation se lance ici."),
    h("a", { class: "btn", href: "#/reponses" }, ic("boite"), "Voir les réponses")))];
  if (!items.find(c => c.id === sel.entretiens)) sel.entretiens = items[0].id;
  const c = items.find(x => x.id === sel.entretiens);

  const liste = h("div", { class: "liste", role: "listbox", "aria-label": "Entretiens" }, items.map(x =>
    h("button", { class: "item" + (x.id === c.id ? " sel" : ""), role: "option", "aria-selected": String(x.id === c.id), onclick: () => { sel.entretiens = x.id; rendre(); } },
      avatar(x.entreprise),
      h("div", { class: "t" }, h("b", {}, x.entreprise), h("small", {}, `${drapeau(x.pays)} ${x.ville}`),
        h("small", {}, x.entretien ? `${fmtDateHeure(x.entretien.paris)}` : aPreparer(x) ? "Dossier à préparer" : x.intitule)),
      h("span", { class: "pill " + (x.reponse === "Offre" ? "ok" : "accent") }, x.reponse === "Offre" ? "Offre" : x.reponse))));

  const dispo = [["prep", "Préparation"], ["rdv", "Rendez-vous"], ["echanges", "Échanges"]];
  if (c.reponse === "Offre") dispo.unshift(["plan", "Plan de départ"], ["depart", "Checklist"]);
  let onglet = ongletDetail[c.id];
  if (!dispo.some(o => o[0] === onglet)) onglet = dispo[0][0];
  const nbMsg = messagesDe(c.id).length;
  const onglets = h("div", { class: "onglets", role: "tablist" }, dispo.map(([k, lib]) =>
    h("button", { role: "tab", "aria-selected": String(k === onglet), onclick: () => { ongletDetail[c.id] = k; rendre(); } }, lib,
      k === "echanges" && nbMsg ? h("span", { class: "pill", style: { marginLeft: "6px", height: "18px" } }, nbMsg) : null)));
  const panneaux = { plan: panneauPlan, prep: panneauPreparation, rdv: panneauRdv, echanges: panneauEchanges, depart: panneauDepart };
  const teteDetail = h("div", { class: "detail-tete" }, avatar(c.entreprise),
    h("div", { style: { minWidth: 0 } }, h("h2", {}, c.entreprise),
      h("div", { class: "sous" }, `${drapeau(c.pays)} ${c.ville}, ${c.pays}`, h("span", { class: "pill" }, c.intitule), VISA[paysFr(c.pays)] ? h("span", { class: "pill warn" }, "Visa") : null)),
    h("div", { class: "droite" }, h("span", { class: "pill ok" }, c.reponse === "Offre" ? "Offre 🎉" : c.reponse)));
  return [tete, h("div", { class: "maitre-detail" }, liste, h("article", { class: "carte detail" }, teteDetail, onglets, panneaux[onglet](c)))];
}

/* ================================================================ coût de la vie & budget */

const PANIERS = {
  courses: ["lait", "pain", "riz", "oeufs", "fromage", "poulet", "pommes", "bananes", "tomates", "pommes_de_terre"],
  repas: ["resto_pas_cher", "fastfood", "cappuccino", "biere_bar"],
  loisirs: ["salle_sport", "cinema", "biere_bar"],
};
const BASE_FR = { courses: 230, repas: 80, loisirs: 50 };   // dépenses mensuelles typiques d'un étudiant en France (hypothèse modifiable)
const THEMES_CV = [
  { id: "logement", titre: "Logement", icone: "accueil", notes: "logement", items: [["loyer_hors_centre", "Appartement 1 pièce hors centre (mois)"], ["loyer_centre", "Appartement 1 pièce en centre-ville (mois)"], ["charges_85m2", "Charges d'un 85 m² (électricité, eau, chauffage)"]] },
  { id: "courses", titre: "Courses", icone: "panier", notes: "nourriture", items: [["lait", "Lait (1 L)"], ["pain", "Pain (500 g)"], ["oeufs", "Œufs (12)"], ["poulet", "Filet de poulet (1 kg)"], ["fromage", "Fromage local (1 kg)"], ["riz", "Riz (1 kg)"], ["pommes", "Pommes (1 kg)"], ["tomates", "Tomates (1 kg)"], ["pommes_de_terre", "Pommes de terre (1 kg)"], ["bananes", "Bananes (1 kg)"]] },
  { id: "repas", titre: "Restaurants & cafés", icone: "tasse", items: [["resto_pas_cher", "Repas dans un restaurant simple"], ["fastfood", "Menu fast-food"], ["cappuccino", "Cappuccino"], ["biere_bar", "Bière pression (0,5 L)"]] },
  { id: "transport", titre: "Transports", icone: "bus", notes: "transport", items: [["pass_mois", "Abonnement transports (mois)"], ["ticket", "Ticket simple"], ["essence", "Essence (1 L)"]] },
  { id: "telecom", titre: "Téléphone & internet", icone: "telephone", items: [["forfait_mobile", "Forfait mobile 10 Go+ (mois)"], ["internet", "Box internet (mois)"]] },
  { id: "loisirs", titre: "Loisirs", icone: "loisirs", items: [["salle_sport", "Salle de sport (mois)"], ["cinema", "Place de cinéma"]] },
];
let paysCV = null;
const brouillonsBudget = {};
let minuteurBudget = null;

const fmtEuro = (n, dec = false) => n === null || n === undefined || isNaN(n) ? "—"
  : (dec && Math.abs(n) < 30 ? n.toLocaleString("fr-FR", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : Math.round(n).toLocaleString("fr-FR")) + " €";
function rapport(fiche, ref, cles) {
  const r = cles.filter(k => fiche.prix[k] && ref.prix[k]).map(k => fiche.prix[k] / ref.prix[k]);
  return r.length ? r.reduce((a, b) => a + b, 0) / r.length : 1;
}
function pillEcart(r, { inverse = false } = {}) {
  const pct = Math.round((r - 1) * 100);
  if (Math.abs(pct) < 5) return h("span", { class: "pill" }, "≈ pareil");
  const cher = inverse ? pct < 0 : pct > 0;
  return h("span", { class: "pill " + (cher ? "warn" : "ok") }, `${pct > 0 ? "+" : ""}${pct} %`);
}
const ficheCV = p => E.cout_vie?.pays?.[paysFr(p)] || null;

function paysCandidatsCV() {
  const l = [...(E.profil.pays || []), ...C().filter(c => c.statut !== "Rejetée").map(c => paysFr(c.pays)), ...Object.keys(E.cout_vie?.pays || {})];
  return [...new Set(l.map(paysFr))].filter(p => p !== "France");
}

// Réglages personnels, communs à tous les pays (enregistrés sous la clé « _moi »)
const CHAMPS_MOI = { salaire_alternance: 0, salaire_maintenu: "oui", aides_france: 0,
  loyer_france: 0, charges_france: 0, telephone_france: 0, assurances: 0, transport_france: 0, abonnements: 0, autres_france: 0 };
let brouillonMoi = null;
let minuteurMoi = null;
const moi = () => brouillonMoi || (brouillonMoi = { ...CHAMPS_MOI, ...(E.budgets?._moi || {}) });

function budgetDefaut(p) {
  const f = ficheCV(p), fr = ficheCV("France");
  const europe = !VISA[p] && p in DRAPEAU;
  return {
    logement: "hors_centre", charges: Math.round((f.prix.charges_85m2 || 0) * 0.4),
    courses: Math.round(BASE_FR.courses * rapport(f, fr, PANIERS.courses)),
    repas: Math.round(BASE_FR.repas * rapport(f, fr, PANIERS.repas)),
    transport: Math.round(f.prix.pass_mois || 0), telephone: Math.round(f.prix.forfait_mobile || 0),
    loisirs: Math.round(BASE_FR.loisirs * rapport(f, fr, PANIERS.loisirs)),
    mois_loyer: 3, voyage: europe ? 250 : 900, visa: 0, gratification: 0, aide_mobilite: 0, aide_ponctuelle: 0,
  };
}
const loyerType = (f, t) => t === "centre" ? f.prix.loyer_centre : t === "coloc" ? f.prix.loyer_hors_centre * 0.6 : f.prix.loyer_hors_centre;

function calculBudget(p, b, m = moi()) {
  const f = ficheCV(p), fr = ficheCV("France");
  const st = E.profil.stage;
  const mois = Math.max(0.5, (dateISO(st.fin) - dateISO(st.debut)) / JOUR / 30.44);
  const loyer = b.loyer ?? Math.round(loyerType(f, b.logement));
  const courant = b.charges + b.courses + b.repas + b.transport + b.telephone + b.loisirs;
  const surPlace = loyer * b.mois_loyer + courant * mois + b.voyage + b.visa;
  const fixesFr = m.loyer_france + m.charges_france + m.telephone_france + m.assurances + m.transport_france + m.abonnements + m.autres_france;
  const enFrance = fixesFr * mois;
  const salaire = m.salaire_maintenu === "oui" ? m.salaire_alternance : 0;
  const revenusMois = (b.gratification || 0) + (b.aide_mobilite || 0) + m.aides_france + salaire;
  const revenus = revenusMois * mois + (b.aide_ponctuelle || 0);
  const depenses = surPlace + enFrance;
  const loyerFr = Math.round(loyerType(fr, b.logement));
  const courantFr = Math.round(fr.prix.charges_85m2 * 0.4) + BASE_FR.courses + BASE_FR.repas + Math.round(fr.prix.pass_mois) + Math.round(fr.prix.forfait_mobile) + BASE_FR.loisirs;
  return { mois, loyer, courant, surPlace, fixesFr, enFrance, salaire, revenusMois, revenus, depenses, solde: revenus - depenses,
    mensuel: loyer + courant, mensuelFr: loyerFr + courantFr, avance: loyer * 3 + b.voyage + b.visa };
}

function sauverBudgetPlusTard(p, b) {
  clearTimeout(minuteurBudget);
  minuteurBudget = setTimeout(() => {
    api(`/api/budget/${encodeURIComponent(p)}`, b).then(r => { E.budgets = { ...(E.budgets || {}), [p]: r.reglages }; }).catch(e => toast(e.message, true));
  }, 700);
}
function sauverMoiPlusTard() {
  clearTimeout(minuteurMoi);
  minuteurMoi = setTimeout(() => {
    api("/api/budget/_moi", moi()).then(r => { E.budgets = { ...(E.budgets || {}), _moi: r.reglages }; }).catch(e => toast(e.message, true));
  }, 700);
}

function carteBudget(p) {
  const b = brouillonsBudget[p] || (brouillonsBudget[p] = { ...budgetDefaut(p), ...(E.budgets?.[p] || {}) });
  const m = moi();
  const o = {};
  const maj = () => {
    const r = calculBudget(p, b, m);
    o.dep.textContent = fmtEuro(r.depenses);
    o.depDetail.textContent = `${fmtEuro(r.surPlace)} sur place + ${fmtEuro(r.enFrance)} en France`;
    o.rev.textContent = fmtEuro(r.revenus);
    o.revDetail.textContent = `${fmtEuro(r.revenusMois)} / mois` + (b.aide_ponctuelle ? ` + ${fmtEuro(b.aide_ponctuelle)} d'aides ponctuelles` : "") + (m.salaire_maintenu !== "oui" && m.salaire_alternance ? " · salaire non compté" : "");
    o.solde.textContent = `${r.solde >= 0 ? "+" : "−"}${fmtEuro(Math.abs(r.solde))}`;
    o.solde.className = r.solde >= 0 ? "pos" : "neg";
    o.soldeDetail.textContent = r.solde >= 0 ? "Tes revenus et aides couvrent le stage" : `Il te faut environ ${fmtEuro(-r.solde)} d'économies`;
    o.avance.textContent = fmtEuro(r.avance);
    o.sousSurPlace.textContent = `${fmtEuro(r.mensuel)} / mois logement compris, + voyage et visa`;
    o.sousFrance.textContent = r.fixesFr ? `${fmtEuro(r.fixesFr)} / mois qui continuent pendant ${r.mois.toFixed(1).replace(".", ",")} mois` : "Rien de renseigné";
    o.sousRevenus.textContent = `${fmtEuro(r.revenusMois)} / mois pendant le stage`;
    o.loyer.placeholder = String(Math.round(loyerType(ficheCV(p), b.logement)));
  };
  const champ = (obj, cle, lib, aide, unite, sauver) => {
    const i = h("input", { class: "input", type: "number", min: 0, step: 1, value: obj[cle] ?? 0, "aria-label": lib,
      oninput: e => { obj[cle] = Math.max(0, +e.target.value || 0); maj(); sauver(); } });
    return h("div", { class: "ligne-budget" }, h("div", {}, h("b", {}, lib), aide ? h("small", {}, aide) : null), h("div", { class: "montant" }, i, h("span", {}, unite)));
  };
  const cp = (cle, lib, aide, unite = "€ / mois") => champ(b, cle, lib, aide, unite, () => sauverBudgetPlusTard(p, b));
  const cm = (cle, lib, aide, unite = "€ / mois") => champ(m, cle, lib, aide, unite, sauverMoiPlusTard);
  const bloc = (titre, sous, oSous, ...lignes) => h("div", { class: "bloc-budget" },
    h("div", { class: "bloc-tete" }, h("b", {}, titre), h("small", {}, sous), oSous), h("div", { class: "lignes-budget" }, lignes));

  const typeLog = h("select", { class: "input", "aria-label": "Type de logement", onchange: e => { b.logement = e.target.value; delete b.loyer; o.loyer.value = ""; maj(); sauverBudgetPlusTard(p, b); } },
    [["hors_centre", "Studio / 1 pièce hors centre"], ["centre", "Studio / 1 pièce en centre-ville"], ["coloc", "Chambre en colocation (≈ 60 % d'un 1 pièce)"]].map(([v, l]) => h("option", { value: v, selected: v === b.logement ? true : null }, l)));
  o.loyer = h("input", { class: "input", type: "number", min: 0, step: 10, value: b.loyer ?? "", "aria-label": "Loyer mensuel",
    oninput: e => { if (e.target.value === "") delete b.loyer; else b.loyer = Math.max(0, +e.target.value || 0); maj(); sauverBudgetPlusTard(p, b); } });
  const maintenu = h("select", { class: "input", "aria-label": "Salaire d'alternance pendant le stage", onchange: e => { m.salaire_maintenu = e.target.value; maj(); sauverMoiPlusTard(); } },
    [["oui", "Continue pendant le stage"], ["non", "S'arrête pendant le stage"]].map(([v, l]) => h("option", { value: v, selected: v === m.salaire_maintenu ? true : null }, l)));
  for (const k of ["dep", "rev", "solde", "avance"]) o[k] = h("b");
  for (const k of ["depDetail", "revDetail", "soldeDetail"]) o[k] = h("small");
  for (const k of ["sousSurPlace", "sousFrance", "sousRevenus"]) o[k] = h("small", { class: "sous-total" });

  const carte = h("section", { class: "carte pad budget" },
    h("h3", {}, `Ton budget pour le stage · ${drapeau(p)} ${p}`),
    h("p", { class: "desc" }, `${semaines(E.profil.stage)} semaines. Les prix sur place sont des moyennes : remplace-les par tes vrais chiffres dès que tu les as. Tes dépenses en France, ton salaire et tes aides françaises sont communs à tous les pays. Tout est enregistré sur ton ordinateur.`),
    h("div", { class: "budget-resultats" },
      h("div", { class: "res" }, h("span", {}, "Dépenses totales"), o.dep, o.depDetail),
      h("div", { class: "res" }, h("span", {}, "Revenus et aides"), o.rev, o.revDetail),
      h("div", { class: "res principal" }, h("span", {}, "Solde du stage"), o.solde, o.soldeDetail),
      h("div", { class: "res" }, h("span", {}, "À avancer avant de partir"), o.avance, h("small", {}, "caution (≈ 2 mois), 1er loyer, voyage, visa"))),
    bloc("Sur place", `Dépenses dans le pays du stage`, o.sousSurPlace,
      h("div", { class: "ligne-budget" }, h("div", {}, h("b", {}, "Logement"), h("small", {}, "Laisse le montant vide pour utiliser la moyenne du pays")),
        h("div", { class: "montant large" }, typeLog, o.loyer, h("span", {}, "€ / mois"))),
      cp("mois_loyer", "Mois de loyer payés", "Une location d'été se loue souvent au mois entier", "mois"),
      cp("charges", "Charges", "Estimation pour un studio ; souvent comprises en colocation : mets 0"),
      cp("courses", "Courses", `Base France ${BASE_FR.courses} € ajustée aux prix du pays`),
      cp("repas", "Restaurants & cafés", `Base France ${BASE_FR.repas} € ajustée`),
      cp("transport", "Transports", "Abonnement mensuel moyen"),
      cp("telephone", "Téléphone sur place", "Dans l'UE, ton forfait français suffit souvent : mets 0"),
      cp("loisirs", "Loisirs", `Base France ${BASE_FR.loisirs} € ajustée`),
      cp("voyage", "Aller-retour", "Estimation grossière : à remplacer par le vrai prix", "€ en tout"),
      cp("visa", "Visa & assurance", "Hors UE : frais de visa, assurance santé internationale", "€ en tout")),
    bloc("En France pendant le stage", "Ce que tu continues de payer en étant parti · commun à tous les pays", o.sousFrance,
      cm("loyer_france", `Loyer à ${villeDepart()}`, "Si tu gardes ton logement pendant le stage ; sinon 0"),
      cm("charges_france", "Charges du logement gardé", "Électricité, internet, eau…"),
      cm("telephone_france", "Forfait téléphone français", "Si tu le gardes"),
      cm("assurances", "Assurances", "Logement, voiture, mutuelle…"),
      cm("transport_france", "Voiture ou transports en France", "Crédit, assurance auto, abonnement que tu ne suspends pas"),
      cm("abonnements", "Abonnements", "Streaming, salle de sport, applis…"),
      cm("autres_france", "Autres dépenses fixes", "Épargne mise de côté chaque mois, aide à la famille…")),
    bloc("Revenus et aides", "Ce que tu touches pendant le stage", o.sousRevenus,
      h("div", { class: "ligne-budget" }, h("div", {}, h("b", {}, "Salaire d'alternance (net)"),
        h("small", {}, "Si tu es en alternance : selon la forme de ta mobilité, ton employeur continue de te payer (mise à disposition) ou ton contrat est mis en pause (mise en veille). À confirmer avec ton employeur et ton CFA.")),
        h("div", { class: "montant large" }, maintenu, (() => { const i = h("input", { class: "input", type: "number", min: 0, step: 10, value: m.salaire_alternance, "aria-label": "Salaire d'alternance net mensuel",
          oninput: e => { m.salaire_alternance = Math.max(0, +e.target.value || 0); maj(); sauverMoiPlusTard(); } }); return i; })(), h("span", {}, "€ / mois"))),
      cp("gratification", "Gratification de l'entreprise d'accueil", "Indiquée dans l'offre ou à demander à l'entreprise"),
      cp("aide_mobilite", "Aide à la mobilité versée chaque mois", "Erasmus+ stage (Europe) ou bourse mensuelle : montant donné par ton école selon le pays"),
      cp("aide_ponctuelle", "Aides versées une fois", "Région, prise en charge par l'OPCO des frais de mobilité des apprentis, aide de l'école…", "€ en tout"),
      cm("aides_france", "Aides qui continuent en France", "Ex. APL si tu gardes ton logement : à vérifier avec la CAF")),
    h("div", { style: { display: "flex", justifyContent: "flex-end" } },
      h("button", { class: "btn petit fantome", title: "Remet les dépenses sur place à leur estimation (tes revenus, aides et dépenses en France sont gardés)", onclick: () => { const garde = { gratification: b.gratification, aide_mobilite: b.aide_mobilite, aide_ponctuelle: b.aide_ponctuelle }; brouillonsBudget[p] = { ...budgetDefaut(p), ...garde }; api(`/api/budget/${encodeURIComponent(p)}`, garde).then(() => { E.budgets[p] = garde; rendre(); }); } }, ic("annuler"), "Revenir aux estimations pour ce pays")));
  maj();
  return carte;
}

function carteAides() {
  const a = E.aides;
  const chercher = h("button", { class: a ? "btn" : "btn primaire", onclick: e => lancerClaude(e.currentTarget, "/api/aides/chercher", "Recherche de tes aides demandée", "Le résultat apparaîtra ici.") }, ic("etincelle"), a ? "Mettre à jour avec Claude" : "Chercher mes aides avec Claude");
  return h("section", { class: "carte pad aides" },
    h("div", { style: { display: "flex", gap: "12px", alignItems: "flex-start", justifyContent: "space-between", flexWrap: "wrap" } },
      h("div", {}, h("h3", {}, "Tes aides possibles"),
        h("p", { class: "desc", style: { margin: 0 } }, a ? `Recherche du ${fmtDate(a.date)}. Vérifie chaque montant auprès de l'organisme avant de compter dessus.`
          : "Claude cherche les aides auxquelles tu as droit selon ton école, ta région et ta situation : Erasmus+, Région, CAF, école, OPCO si tu es apprenti… avec les montants publiés, les conditions et les démarches.")),
      chercher),
    a ? h("div", { class: "doc", style: { marginTop: "14px" } }, markdown(a.texte)) : null);
}

function vueCoutVie() {
  const cv = E.cout_vie || { pays: {} };
  const tete = pageTete("Coût de la vie", "Compare les prix de la France avec chaque pays, vois ce qui change au quotidien, et calcule ton budget : dépenses sur place et en France, salaire d'alternance, aides.");
  const fr = ficheCV("France");
  if (!fr) return [tete, h("div", { class: "carte" }, h("div", { class: "vide" }, h("h3", {}, "Pas encore de données")))];
  const tous = paysCandidatsCV();
  const segParam = decodeURIComponent((location.hash.split("/")[2] || ""));
  if (segParam && tous.includes(paysFr(segParam))) paysCV = paysFr(segParam);
  const prioritaire = C().find(c => c.reponse === "Offre") || C().find(c => ["Entretien", "Test"].includes(c.reponse)) || C().find(c => c.statut !== "Rejetée" && ficheCV(c.pays));
  if (!paysCV || !ficheCV(paysCV)) paysCV = (prioritaire && ficheCV(prioritaire.pays) ? paysFr(prioritaire.pays) : tous.find(p => ficheCV(p))) || null;

  const enjeu = new Set(C().filter(c => ["Offre", "Entretien", "Test"].includes(c.reponse)).map(c => paysFr(c.pays)));
  const puces = h("div", { class: "puces" }, tous.sort((a, b) => (enjeu.has(b) - enjeu.has(a)) || a.localeCompare(b, "fr")).map(p => ficheCV(p)
    ? puce(p, p === paysCV, () => { paysCV = p; history.replaceState(null, "", "#/budget/" + encodeURIComponent(p)); rendre(); }, h("span", { "aria-hidden": "true" }, drapeau(p)), enjeu.has(p) ? h("span", { class: "visa", style: { color: "var(--ok)", background: "var(--ok-soft)" } }, "OFFRE/ENTRETIEN") : null)
    : h("button", { type: "button", class: "puce manquant", title: "Pas encore de fiche : demander à Claude de la préparer", onclick: e => lancerClaude(e.currentTarget, `/api/coutvie/${encodeURIComponent(p)}`, `Fiche « ${p} » demandée`, "La fiche apparaîtra ici une fois enregistrée.") },
      h("span", { "aria-hidden": "true" }, drapeau(p)), h("span", {}, p), ic("plus"))));
  if (!paysCV) return [tete, h("div", { class: "carte pad" }, puces)];

  const f = ficheCV(paysCV);
  const rLoyer = f.prix.loyer_hors_centre / fr.prix.loyer_hors_centre;
  const rCourses = rapport(f, fr, PANIERS.courses), rRepas = rapport(f, fr, PANIERS.repas);
  const bilan = calculBudget(paysCV, { ...budgetDefaut(paysCV) });
  const synthese = h("section", { class: "carte cv-synthese" },
    h("div", { class: "cv-drapeau" }, drapeau(paysCV)),
    h("div", { style: { flex: "1 1 260px" } }, h("h2", {}, `${paysCV} comparé à la France`),
      h("p", {}, `Budget mensuel courant estimé : ${fmtEuro(bilan.mensuel)} contre ${fmtEuro(bilan.mensuelFr)} en France (studio hors centre, courses, sorties, transports, téléphone).`),
      h("div", { class: "cv-chips" }, h("span", {}, "Loyer ", pillEcart(rLoyer)), h("span", {}, "Courses ", pillEcart(rCourses)), h("span", {}, "Restaurants ", pillEcart(rRepas)),
        h("span", {}, "Transports ", pillEcart(f.prix.pass_mois / fr.prix.pass_mois)), h("span", {}, "Salaire moyen ", pillEcart(f.prix.salaire_net / fr.prix.salaire_net, { inverse: true })))),
    h("div", { class: "cv-gros" }, pillEcart(bilan.mensuel / bilan.mensuelFr), h("small", {}, "coût de la vie global")));

  const cartes = THEMES_CV.map(t => {
    const r = rapport(f, fr, t.items.map(x => x[0]));
    const notes = t.notes ? (f.notes?.[t.notes] || []) : [];
    return h("section", { class: "carte cv-theme" },
      h("div", { class: "cv-theme-tete" }, h("div", { class: "ic" }, ic(t.icone)), h("h3", {}, t.titre), pillEcart(r)),
      h("table", { class: "cv-prix" }, h("thead", {}, h("tr", {}, h("th", {}, ""), h("th", {}, "🇫🇷 France"), h("th", {}, `${drapeau(paysCV)} ${paysCV}`), h("th", {}, ""))),
        h("tbody", {}, t.items.map(([k, lib]) => {
          const a = fr.prix[k], b = f.prix[k];
          return h("tr", {}, h("td", {}, lib), h("td", {}, fmtEuro(a, true)), h("td", {}, h("b", {}, fmtEuro(b, true))), h("td", {}, a && b ? pillEcart(b / a) : null));
        }))),
      notes.length ? h("div", { class: "cv-notes" }, h("b", {}, "Ce qui change"), h("ul", {}, notes.map(n => h("li", {}, n)))) : null);
  });
  const quotidien = f.notes?.quotidien?.length ? h("section", { class: "carte cv-theme" },
    h("div", { class: "cv-theme-tete" }, h("div", { class: "ic" }, ic("globe")), h("h3", {}, "Vie quotidienne")),
    h("ul", { class: "cv-notes-liste" }, f.notes.quotidien.map(n => h("li", {}, n)))) : null;

  const src = cv.source || {};
  const pied = h("div", { class: "cv-source" },
    h("span", {}, `Source : `, lienExterne(f.lien || src.url, "Numbeo"), ` (${src.periode || f.maj}). ${src.avertissement || ""}`),
    h("button", { class: "btn petit", onclick: e => lancerClaude(e.currentTarget, `/api/coutvie/${encodeURIComponent(paysCV)}`, `Mise à jour de « ${paysCV} » demandée`) }, ic("relance"), "Mettre à jour avec Claude"));

  return [tete, h("div", { class: "carte pad", style: { marginBottom: "14px" } }, h("p", { class: "desc", style: { marginBottom: "10px" } }, "Choisis un pays. Les pays grisés n'ont pas encore de fiche : clique dessus pour la faire préparer par Claude."), puces),
    synthese, h("div", { class: "cv-grille" }, cartes, quotidien), carteBudget(paysCV), carteAides(), pied];
}

/* ================================================================ veille & échéances */

function joursAvant(iso) { return Math.ceil((dateISO(iso) - dateISO(E.aujourdhui)) / JOUR); }

function vueVeille() {
  const v = E.veille || [];
  const actives = v.filter(x => x.statut !== "Archivée");
  const archivees = v.filter(x => x.statut === "Archivée");
  const tete = pageTete("Veille", `Les entreprises dont les stages d'été ${E.profil.stage.debut.slice(0, 4)} ne sont pas encore publiés. L'agent revérifie chaque piste une fois par semaine, à la recherche de 8 h.`,
    h("button", { class: "btn", onclick: e => lancerClaude(e.currentTarget, "/api/veille/verifier", "Vérification de la veille demandée", "Les constats apparaîtront ici.") }, ic("relance"), "Vérifier maintenant"));

  // échéances
  const ech = [
    ...C().filter(c => c.date_limite && ["À valider", "Programmée", "À compléter (portail)"].includes(c.statut))
      .map(c => ({ date: c.date_limite, titre: c.entreprise, sous: `Date limite · ${c.intitule}`, href: c.statut === "À compléter (portail)" ? "#/portail" : "#/valider", pays: c.pays })),
    ...C().filter(c => c.entretien && c.entretien.paris >= E.aujourdhui)
      .map(c => ({ date: c.entretien.paris.slice(0, 10), titre: c.entreprise, sous: `${c.entretien.format} à ${c.entretien.paris.slice(11, 16)} (Paris)`, href: "#/entretiens", pays: c.pays })),
  ].sort((a, b) => (a.date > b.date ? 1 : -1));
  const blocEch = h("div", { class: "carte pad" }, h("h3", {}, "Échéances"),
    h("p", { class: "desc" }, ech.length ? "Dates limites des candidatures en attente et rendez-vous à venir." : "Aucune date limite connue pour l'instant. Beaucoup d'offres d'été sortent entre janvier et avril."),
    ech.length ? h("div", { class: "echeances" }, ech.map(x => {
      const j = joursAvant(x.date);
      return h("a", { class: "echeance", href: x.href },
        h("div", { class: "ech-date" }, h("b", {}, dateISO(x.date).getDate()), h("span", {}, dateISO(x.date).toLocaleDateString("fr-FR", { month: "short" }))),
        h("div", { style: { minWidth: 0, flex: 1 } }, h("b", {}, `${drapeau(x.pays)} ${x.titre}`), h("small", {}, x.sous)),
        h("span", { class: "pill " + (j < 0 ? "" : j <= 7 ? "danger" : j <= 21 ? "warn" : "") }, j < 0 ? "passée" : j === 0 ? "aujourd'hui" : `J-${j}`));
    })) : null);

  const tonStatut = { "Offre publiée": "ok", "Rien de neuf": "", "À surveiller": "accent", "Archivée": "" };
  const carte = x => h("article", { class: "carte veille" + (x.statut === "Offre publiée" ? " alerte-ok" : "") },
    h("div", { class: "veille-tete" }, avatar(x.entreprise),
      h("div", { style: { minWidth: 0, flex: 1 } }, h("b", {}, x.entreprise), h("small", {}, `${drapeau(x.pays)} ${[x.ville, x.pays].filter(Boolean).join(", ")}`)),
      h("span", { class: "pill " + (tonStatut[x.statut] || "") }, x.statut === "Offre publiée" ? "Offre publiée 🎉" : x.statut)),
    x.pourquoi ? h("p", { class: "veille-pq" }, x.pourquoi) : null,
    h("div", { class: "veille-infos" },
      h("span", {}, ic("calendrier"), `Attendu : ${x.attendu || "?"}`),
      h("span", {}, ic("check"), x.derniere_verif ? `Vérifiée ${x.derniere_verif === E.aujourdhui ? "aujourd'hui" : "le " + fmtCourt(x.derniere_verif)}` : "Jamais vérifiée")),
    x.constat ? h("div", { class: "veille-constat" }, x.constat) : null,
    h("div", { class: "veille-actions" },
      x.lien ? lienExterne(x.lien, ic("lien"), "Page carrières") : h("span", { class: "suggestion" }, "Page carrières à trouver par l'agent"),
      h("span", { class: "espace" }),
      h("button", { class: "btn petit fantome", onclick: e => faire(e.currentTarget, () => api(`/api/veille/${encodeURIComponent(x.id)}/${x.statut === "Archivée" ? "reactiver" : "archiver"}`), x.statut === "Archivée" ? "Piste réactivée" : "Piste archivée") },
        x.statut === "Archivée" ? "Réactiver" : "Archiver")));

  // ajout
  const f = { entreprise: "", pays: "", lien: "", attendu: "", pourquoi: "" };
  const inp = (k, ph) => h("input", { class: "input", placeholder: ph, oninput: e => { f[k] = e.target.value; } });
  const listePays = h("datalist", { id: "liste-pays" }, Object.keys(DRAPEAU).map(p => h("option", { value: p })));
  const formulaire = h("div", { class: "carte pad" }, h("h3", {}, "Surveiller une entreprise"),
    h("p", { class: "desc" }, "Une entreprise qui t'intéresse mais n'a rien publié ? Ajoute-la : l'agent passera voir sa page carrières chaque semaine."),
    h("div", { class: "grille-form" },
      h("label", { class: "champ" }, h("span", {}, "Entreprise"), inp("entreprise", "ex. ABB Robotics")),
      h("label", { class: "champ" }, h("span", {}, "Pays"), (() => { const i = inp("pays", "ex. Suède"); i.setAttribute("list", "liste-pays"); return i; })()),
      h("label", { class: "champ" }, h("span", {}, "Page carrières (si tu l'as)"), inp("lien", "https://…")),
      h("label", { class: "champ" }, h("span", {}, "Quand les offres sortent"), inp("attendu", "ex. janvier 2027"))),
    h("label", { class: "champ", style: { marginTop: "12px" } }, h("span", {}, "Pourquoi elle t'intéresse"), inp("pourquoi", "ex. Robotique industrielle, programme de stage d'été")),
    listePays,
    h("div", { style: { marginTop: "12px" } }, h("button", { class: "btn primaire", onclick: e => faire(e.currentTarget, () => api("/api/veille/ajouter", f), "Ajoutée à la veille") }, ic("plus"), "Ajouter")));

  return [tete, blocEch,
    h("h2", { class: "titre-section" }, `Pistes surveillées · ${actives.length}`),
    actives.length ? h("div", { class: "grille-veille" }, actives.map(carte)) : h("p", { style: { color: "var(--muted)" } }, "Aucune piste surveillée."),
    formulaire,
    archivees.length ? h("details", { class: "archives" }, h("summary", {}, `Archivées · ${archivees.length}`), h("div", { class: "grille-veille" }, archivees.map(carte))) : null];
}

/* ================================================================ statistiques (Suivi) */

const POSITIVES = ["Entretien", "Test", "Offre"];
const estHumaine = c => !["Aucune", "Automatique"].includes(c.reponse);

function blocStats() {
  const env = C().filter(c => ["Envoyée", "Soumise (portail)"].includes(c.statut));
  if (!env.length) return h("div", { class: "carte pad stats-vide" }, ic("suivi"), h("span", {}, "Les statistiques apparaîtront après tes premiers envois : taux de réponse par pays, par type de candidature et par canal."));
  const rep = env.filter(estHumaine), pos = env.filter(c => POSITIVES.includes(c.reponse));
  const delais = rep.filter(c => c.date_reponse && c.date_envoi).map(c => (dateISO(c.date_reponse) - dateISO(c.date_envoi)) / JOUR);
  const pct = (a, b) => b ? Math.round(100 * a / b) : 0;
  const kpi = (k, v, s) => h("div", { class: "carte stat" }, h("div", { class: "k" }, k), h("b", {}, v), h("small", {}, s));
  const groupe = (titre, cle) => {
    const g = {};
    for (const c of env) { const k = cle(c); (g[k] = g[k] || []).push(c); }
    const lignes = Object.entries(g).sort((a, b) => b[1].length - a[1].length);
    return h("div", { class: "carte pad" }, h("h3", {}, titre),
      h("table", { class: "stats-table" }, h("thead", {}, h("tr", {}, h("th", {}, ""), h("th", {}, "Envoyées"), h("th", {}, "Réponses"), h("th", {}, "Positives"), h("th", { style: { width: "34%" } }, "Taux de réponse"))),
        h("tbody", {}, lignes.map(([k, l]) => {
          const r = l.filter(estHumaine).length, p = l.filter(c => POSITIVES.includes(c.reponse)).length;
          return h("tr", {}, h("td", {}, k), h("td", {}, l.length), h("td", {}, r), h("td", {}, p),
            h("td", {}, h("div", { class: "barre-taux" }, h("i", { style: { width: pct(r, l.length) + "%" } }), h("span", {}, pct(r, l.length) + " %"))));
        }))));
  };
  // conseil : groupe avec au moins 3 envois et le meilleur taux
  const types = {};
  for (const c of env) { const k = c.type === "spontanee" ? "les candidatures spontanées" : "les offres publiées"; (types[k] = types[k] || []).push(c); }
  const meilleurs = Object.entries(types).filter(([, l]) => l.length >= 3).map(([k, l]) => [k, pct(l.filter(estHumaine).length, l.length)]).sort((a, b) => b[1] - a[1]);
  return [
    h("div", { class: "stats" },
      kpi("Envoyées", env.length, `${env.filter(c => c.mode === "mail").length} par mail · ${env.filter(c => c.mode !== "mail").length} sur portail`),
      kpi("Taux de réponse", pct(rep.length, env.length) + " %", `${rep.length} réponse${rep.length > 1 ? "s" : ""} (hors accusés automatiques)`),
      kpi("Réponses positives", pos.length, "entretiens, tests, offres"),
      kpi("Délai de réponse", delais.length ? `${Math.round(delais.reduce((a, b) => a + b, 0) / delais.length)} j` : "—", "en moyenne")),
    meilleurs.length >= 2 ? h("div", { class: "alerte info", style: { marginBottom: "14px" } }, h("b", {}, ic("etincelle"), "À retenir"),
      `Pour l'instant, ${meilleurs[0][0]} obtiennent le plus de réponses (${meilleurs[0][1]} %). Tu peux le dire à l'agent dans Profil › Consignes.`) : null,
    h("div", { class: "grille-stats" },
      groupe("Par pays", c => `${drapeau(c.pays)} ${paysFr(c.pays)}`),
      groupe("Par type", c => c.type === "spontanee" ? "Spontanée" : "Offre publiée"),
      groupe("Par canal", c => c.mode === "mail" ? "Mail" : "Portail"),
      groupe("Par langue", c => (c.langue || "?").toUpperCase())),
  ];
}

/* ================================================================ LinkedIn */

function textesLinkedIn(c) {
  const st = E.profil.stage;
  const fr = c.langue === "fr";
  const dates = fr ? `du ${fmtDate(st.debut)} au ${fmtDate(st.fin)}` : `${fmtDate(st.debut, "en")} – ${fmtDate(st.fin, "en")}`;
  const deja = ["Envoyée", "Soumise (portail)"].includes(c.statut);
  const quoi = fr ? (c.type === "spontanee" ? "un stage" : `le poste « ${c.intitule} »`) : (c.type === "spontanee" ? "an internship" : `the ${c.intitule} position`);
  const k = CAND();
  const introFr = k.intro_fr || `je suis étudiant(e) à ${ecole()}`, introEn = k.intro_en || `I'm a student at ${ecole()}`;
  const phraseFr = k.phrase_fr || `Je suis étudiant(e) à ${ecole()}.`, phraseEn = k.phrase_en || `I am a student at ${ecole()}.`;
  const note = fr
    ? `Bonjour, ${introFr}. ${deja ? "J'ai candidaté" : "Je candidate"} chez ${c.entreprise} pour ${quoi} (${semaines(st)} semaines, été ${st.debut.slice(0, 4)}) et serais ravi(e) d'échanger. ${k.prenom || ""}`.trim()
    : `Hello, ${introEn}. I ${deja ? "have applied" : "am applying"} to ${c.entreprise} for ${quoi} (${semaines(st)} weeks, summer ${st.debut.slice(0, 4)}) and would be glad to connect. Best, ${k.prenom || ""}`.trim();
  const message = fr
    ? `Bonjour,\n\nMerci d'avoir accepté ma demande. ${deja ? `J'ai envoyé ma candidature à ${c.entreprise} le ${fmtDate(c.date_envoi)}` : `Je prépare ma candidature chez ${c.entreprise}`} pour ${quoi}, ${dates}.\n\n${phraseFr}\n\nSi vous n'êtes pas la bonne personne, pourriez-vous m'indiquer qui contacter ? Je vous remercie par avance.\n\nBien cordialement,\n${nomComplet()}`
    : `Hello,\n\nThank you for connecting. ${deja ? `I sent my application to ${c.entreprise} on ${fmtDate(c.date_envoi, "en")}` : `I am preparing my application to ${c.entreprise}`} for ${quoi}, from ${dates}.\n\n${phraseEn}\n\nIf you are not the right person, could you tell me who I should contact? Thank you for your time.\n\nKind regards,\n${nomComplet()}`;
  const recherche = "https://www.linkedin.com/search/results/people/?keywords=" + encodeURIComponent(`${c.entreprise} ${fr ? "recrutement" : "recruiter"}`);
  return { note, message, recherche };
}

function noteContact(note, contact) {
  // Personnalise « Hello, » / « Bonjour, » avec le prénom (jamais Mr ou Ms).
  const prenom = (contact.nom || "").trim().split(/\s+/)[0];
  if (!prenom) return note;
  return note.replace(/^Hello,/, `Hello ${prenom},`).replace(/^Bonjour,/, `Bonjour ${prenom},`);
}

function panneauLinkedIn(c) {
  const t = textesLinkedIn(c);
  const bloc = (titre, texte, aide, max) => {
    const ta = h("textarea", { class: "input", style: { minHeight: max ? "110px" : "240px" } }); ta.value = texte;
    const compteur = max ? h("small", { class: "compteur" }) : null;
    const majC = () => { if (compteur) { compteur.textContent = `${ta.value.length} / ${max} caractères`; compteur.classList.toggle("trop", ta.value.length > max); } };
    ta.oninput = majC; majC();
    return { ta, el: h("div", { class: "champ" }, h("span", {}, titre), h("small", { style: { color: "var(--muted)" } }, aide), ta,
      h("div", { style: { display: "flex", gap: "8px", alignItems: "center" } },
        h("button", { class: "btn petit", onclick: () => navigator.clipboard.writeText(ta.value).then(() => toast("Copié : colle-le dans LinkedIn")) }, ic("fichier"), "Copier"), compteur)) };
  };
  const note = bloc("Note de demande de connexion", t.note, "LinkedIn limite la note à 300 caractères. Le prénom du contact est ajouté automatiquement.", 300);
  const message = bloc("Message après acceptation", t.message, "À envoyer une fois la demande acceptée.");
  const contacts = c.contacts || [];
  const ouvrir = k => {
    const texte = noteContact(note.ta.value, k);
    navigator.clipboard.writeText(texte).then(() => toast(`Note copiée pour ${k.nom} : clique « Se connecter », « Ajouter une note », colle, puis envoie.`), () => toast("Copie impossible : copie la note à la main.", true));
    window.open(k.lien, "_blank", "noopener");
  };
  const chercher = h("button", { class: contacts.length ? "btn" : "btn primaire", onclick: e => lancerClaude(e.currentTarget, `/api/${encodeURIComponent(c.id)}/contacts`, "Recherche d'interlocuteurs demandée", "Les contacts apparaîtront ici.") }, ic("recherche"), contacts.length ? "Chercher d'autres interlocuteurs" : "Trouver un interlocuteur");
  const liste = contacts.length
    ? h("div", { class: "contacts" }, contacts.map(k => h("div", { class: "contact" }, avatar(k.nom),
        h("div", { style: { minWidth: 0, flex: 1 } }, h("b", {}, k.nom), h("small", {}, k.poste), k.pourquoi ? h("small", { class: "pq" }, k.pourquoi) : null,
          k.source && k.source !== k.lien ? h("small", {}, lienExterne(k.source, "source ↗")) : null),
        h("button", { class: "btn petit primaire", onclick: () => ouvrir(k) }, ic("lien"), "Ouvrir et copier la note"))))
    : h("p", { style: { margin: 0, color: "var(--muted)" } }, "Aucun interlocuteur pour l'instant. Claude peut en chercher 1 à 3 (recrutement ou équipe visée), à partir d'informations professionnelles publiques.");
  return h("div", { class: "panneau" },
    h("div", { class: "alerte info" }, h("b", {}, ic("lien"), "Un contact direct augmente tes chances"),
      "Claude trouve les bonnes personnes ; tu envoies toi-même la demande de connexion (LinkedIn interdit l'envoi automatique, ton compte serait en danger)."),
    h("div", { style: { display: "flex", gap: "8px", flexWrap: "wrap", alignItems: "center" } }, chercher,
      lienExterne(t.recherche, ic("recherche"), `Chercher moi-même chez ${c.entreprise}`)),
    liste, note.el, message.el);
}

/* ================================================================ suivi */

function vueSuivi() {
  const tout = trier(listes.suivi()).sort((a, b) => (b.date_envoi || b.date_trouvee) > (a.date_envoi || a.date_trouvee) ? 1 : -1);
  const filtres = { tout: () => true, envoyees: c => c.statut === "Envoyée" || c.statut === "Soumise (portail)", reponses: c => c.reponse !== "Aucune", ecartees: c => c.statut === "Rejetée" || c.statut === "Erreur" };
  const items = tout.filter(filtres[filtreSuivi]);
  const seg = h("div", { class: "segment", role: "group", "aria-label": "Filtre" }, [["tout", "Tout"], ["envoyees", "Envoyées"], ["reponses", "Réponses"], ["ecartees", "Écartées"]].map(([k, l]) =>
    h("button", { "aria-pressed": String(k === filtreSuivi), onclick: () => { filtreSuivi = k; rendre(); } }, l)));
  const pillStatut = c => {
    if (c.statut === "Rejetée") return h("span", { class: "pill" }, "Écartée");
    if (c.statut === "Erreur") return h("span", { class: "pill danger" }, "Erreur");
    if (c.reponse === "Offre") return h("span", { class: "pill ok" }, "Offre 🎉");
    if (["Entretien", "Test"].includes(c.reponse)) return h("span", { class: "pill ok" }, c.reponse);
    if (c.reponse === "Refus") return h("span", { class: "pill danger" }, "Refus");
    if (c.date_relance) return h("span", { class: "pill info" }, "Relancée");
    return h("span", { class: "pill accent" }, c.statut === "Soumise (portail)" ? "Soumise" : "Envoyée");
  };
  const ligne = c => {
    const fin = c.statut === "Rejetée" || c.statut === "Erreur"
      ? h("button", { class: "btn petit", onclick: e => faire(e.currentTarget, () => act(c.id, "restaurer"), "Restaurée") }, ic("annuler"), "Restaurer")
      : selectReponse(c);
    return h("tr", {},
      h("td", {}, h("div", { class: "ent" }, avatar(c.entreprise), h("div", {}, h("b", {}, c.entreprise), h("div", { style: { color: "var(--muted)", fontSize: "12px" } }, c.intitule)))),
      h("td", { class: "masquer" }, `${drapeau(c.pays)} ${c.pays}`),
      h("td", { class: "masquer" }, c.date_envoi ? fmtCourt(c.date_envoi) : "—"),
      h("td", {}, pillStatut(c)),
      h("td", { class: "masquer", style: { color: "var(--muted)" } }, c.mode !== "mail" ? "Portail" : c.date_relance ? `Faite le ${fmtCourt(c.date_relance)}` : c.relance_due ? `Le ${fmtCourt(c.relance_due)}` : "—"),
      h("td", {}, fin));
  };
  return [pageTete("Suivi", "Toutes tes candidatures envoyées, leurs réponses et les relances.", seg), blocStats(),
    items.length
      ? h("div", { class: "carte", style: { overflow: "auto" } }, h("table", { class: "table" },
          h("thead", {}, h("tr", {}, h("th", {}, "Entreprise"), h("th", { class: "masquer" }, "Pays"), h("th", { class: "masquer" }, "Envoi"), h("th", {}, "Statut"), h("th", { class: "masquer" }, "Relance"), h("th", {}, "Réponse"))),
          h("tbody", {}, items.map(ligne))))
      : h("div", { class: "carte" }, h("div", { class: "vide" }, h("div", { class: "rond" }, ic("suivi")), h("h3", {}, "Rien ici pour l'instant"), h("p", {}, "Les candidatures envoyées apparaîtront ici.")))];
}

/* ================================================================ profil */

function marquerModifie() { profilModifie = true; rendreBarreSauver(); }

function rendreBarreSauver() {
  const b = $("#barre-sauver");
  b.classList.toggle("visible", profilModifie && route() === "profil");
}

function puce(libelle, actif, onclick, avant = null, apres = null) {
  return h("button", { type: "button", class: "puce", "aria-pressed": String(actif), onclick }, avant, h("span", {}, libelle), apres);
}

function section(num, titre, texte, ...contenu) {
  return h("section", { class: "carte section" },
    h("div", { class: "gauche" }, h("div", { class: "num" }, num), h("h3", {}, titre), h("p", {}, texte)),
    h("div", {}, contenu));
}

function basculerDans(liste, val) {
  const i = liste.indexOf(val);
  if (i >= 0) liste.splice(i, 1); else liste.push(val);
  marquerModifie(); rendre();
}

function champAjout(placeholder, ajouter) {
  const inp = h("input", { class: "input", placeholder, onkeydown: e => { if (e.key === "Enter") { e.preventDefault(); go(); } } });
  const go = () => { const v = inp.value.trim(); if (v) { ajouter(v); inp.value = ""; } };
  return h("div", { class: "ajout" }, inp, h("button", { class: "btn", type: "button", onclick: go }, ic("plus"), "Ajouter"));
}

function vueProfil() {
  const p = brouillonProfil;
  const st = p.stage;

  // 0. moi
  p.candidat = p.candidat || {};
  const k = p.candidat;
  if (!Array.isArray(k.adresse)) k.adresse = ["", ""];
  while (k.adresse.length < 2) k.adresse.push("");
  const champMoi = (cle, lib, ph, type = "text") => h("label", { class: "champ" }, h("span", {}, lib),
    h("input", { class: "input", type, value: k[cle] || "", placeholder: ph, oninput: e => { k[cle] = e.target.value; marquerModifie(); } }));
  const ligneAdresse = (i, ph) => h("input", { class: "input", value: k.adresse[i] || "", placeholder: ph, oninput: e => { k.adresse[i] = e.target.value; marquerModifie(); } });
  const zone = (cle, lib, ph) => { const t = h("textarea", { class: "input", style: { minHeight: "64px" }, placeholder: ph, oninput: e => { k[cle] = e.target.value; marquerModifie(); } }); t.value = k[cle] || ""; return h("label", { class: "champ" }, h("span", {}, lib), t); };
  const s0 = section(1, "Moi", "Ton identité : en-tête des lettres, signature des mails et textes LinkedIn.",
    h("div", { class: "grille-form" }, champMoi("prenom", "Prénom", "Camille"), champMoi("nom", "Nom", "Martin"),
      champMoi("email", "E-mail de candidature", "prenom.nom@ecole.fr", "email"), champMoi("telephone", "Téléphone", "+33 6 …"),
      h("label", { class: "champ" }, h("span", {}, "Adresse (ligne 1)"), ligneAdresse(0, "12 rue …")),
      h("label", { class: "champ" }, h("span", {}, "Adresse (ligne 2)"), ligneAdresse(1, "35000 Rennes, France")),
      champMoi("ville_depart", "Ville de départ", "Rennes"), champMoi("ecole", "École", "ECAM Louis de Broglie, Rennes"),
      champMoi("formation", "Formation", "Élève ingénieur en génie industriel"), champMoi("alternance", "Alternance (si tu en as une)", "Entreprise et poste")),
    h("div", { style: { display: "grid", gap: "12px", marginTop: "12px" } },
      zone("intro_fr", "Présentation courte (français)", "je suis élève ingénieur à … et apprenti chez …"),
      zone("intro_en", "Présentation courte (anglais)", "I'm an engineering student at … and an apprentice at …"),
      zone("phrase_fr", "Présentation en une phrase (français)", "Je suis … où je travaille sur …"),
      zone("phrase_en", "Présentation en une phrase (anglais)", "I am … where I work on …")));

  // 1. dates
  const debut = h("input", { class: "input", type: "date", value: st.debut, onchange: e => { st.debut = e.target.value; marquerModifie(); rendre(); } });
  const fin = h("input", { class: "input", type: "date", value: st.fin, onchange: e => { st.fin = e.target.value; marquerModifie(); rendre(); } });
  const nbSem = st.debut && st.fin ? semaines(st) : 0;
  const souplesse = h("input", { type: "range", min: 0, max: 30, step: 1, value: st.souplesse_jours, oninput: e => { st.souplesse_jours = +e.target.value; e.target.closest(".curseur").querySelector("b").textContent = `± ${st.souplesse_jours} jours`; marquerModifie(); } });
  const s1 = section(2, "Dates du stage", "Elles sont écrites dans chaque lettre et chaque mail.",
    h("div", { class: "dates" }, h("label", { class: "champ" }, h("span", {}, "Début"), debut), h("label", { class: "champ" }, h("span", {}, "Fin"), fin)),
    h("div", { class: "duree" }, ic("calendrier"), nbSem > 0 ? `${nbSem} semaines, du ${fmtDate(st.debut)} au ${fmtDate(st.fin)}` : "La fin doit être après le début"),
    h("div", { class: "curseur", style: { marginTop: "16px" } }, h("div", { class: "haut" }, h("span", {}, "Souplesse acceptée sur les dates d'une offre"), h("b", {}, `± ${st.souplesse_jours} jours`)), souplesse));

  // 2. domaines
  const tousDomaines = [...DOMAINES, ...p.domaines.filter(d => !DOMAINES.includes(d))];
  const s2 = section(3, "Domaines", "Clique dans l'ordre de tes priorités : le n°1 est le plus important pour l'agent.",
    h("div", { class: "puces" }, tousDomaines.map(d => {
      const rang = p.domaines.indexOf(d);
      return puce(d, rang >= 0, () => basculerDans(p.domaines, d), rang >= 0 ? h("span", { class: "rang" }, rang + 1) : null);
    })),
    champAjout("Autre domaine (ex. Nucléaire, Médical…)", v => { if (!p.domaines.includes(v)) p.domaines.push(v); marquerModifie(); rendre(); }));

  // 3. pays
  const setPays = (liste, on) => { for (const n of liste) { const i = p.pays.indexOf(n); if (on && i < 0) p.pays.push(n); if (!on && i >= 0) p.pays.splice(i, 1); } marquerModifie(); rendre(); };
  const ue = REGIONS[0][2].map(x => x[0]).concat(REGIONS[1][2].map(x => x[0]));
  const raccourcis = h("div", { class: "raccourcis" },
    h("button", { class: "btn petit", type: "button", onclick: () => setPays(ue, true) }, "🇪🇺 Toute l'Europe sans visa"),
    h("button", { class: "btn petit", type: "button", onclick: () => setPays(["Irlande", "Royaume-Uni", "Malte", "Canada", "États-Unis", "Australie", "Nouvelle-Zélande", "Singapour"], true) }, "Pays anglophones"),
    h("button", { class: "btn petit", type: "button", onclick: () => setPays(["Belgique", "Suisse", "Luxembourg", "Canada", "Maroc", "Tunisie", "Sénégal"], true) }, "Pays francophones"),
    h("button", { class: "btn petit fantome", type: "button", onclick: () => { p.pays.splice(0); marquerModifie(); rendre(); } }, "Tout effacer"));
  const regions = REGIONS.map(([nom, visa, pays]) => {
    const noms = pays.map(x => x[0]); const tousOn = noms.every(n => p.pays.includes(n));
    return h("div", { class: "region" },
      h("div", { class: "region-tete" }, h("b", {}, nom), h("small", {}, visa ? "visa ou autorisation de stage à prévoir" : "sans visa"),
        h("button", { class: "btn petit fantome", type: "button", onclick: () => setPays(noms, !tousOn) }, tousOn ? "Aucun" : "Tous")),
      h("div", { class: "puces" }, pays.map(([n, f]) => puce(n, p.pays.includes(n), () => basculerDans(p.pays, n), h("span", { "aria-hidden": "true" }, f), visa ? h("span", { class: "visa", title: "Visa ou autorisation de stage à prévoir" }, "VISA") : null))));
  });
  const autresPays = p.pays.filter(n => !(n in DRAPEAU));
  const s3 = section(4, "Pays", `${p.pays.length} pays sélectionné${p.pays.length > 1 ? "s" : ""}. L'agent ne cherchera que dans ces pays.`,
    raccourcis, regions,
    autresPays.length ? h("div", { class: "puces", style: { marginBottom: "8px" } }, autresPays.map(n => puce(n, true, () => basculerDans(p.pays, n), h("span", { "aria-hidden": "true" }, "🌍")))) : null,
    champAjout("Autre pays ou ville (ex. Québec, Munich…)", v => { if (!p.pays.includes(v)) p.pays.push(v); marquerModifie(); rendre(); }));

  // 4. postes & langues
  const s4 = section(5, "Postes & langues", "Les intitulés que l'agent tape dans les moteurs de recherche, et les langues de travail que tu acceptes.",
    h("div", { class: "champ" }, h("span", {}, "Intitulés de poste")),
    h("div", { class: "puces", style: { marginTop: "8px" } }, p.intitules.map(t => puce(t, true, () => basculerDans(p.intitules, t), null))),
    champAjout("Ajouter un intitulé (ex. Robotics Intern)", v => { if (!p.intitules.includes(v)) p.intitules.push(v); marquerModifie(); rendre(); }),
    h("div", { class: "champ", style: { marginTop: "20px" } }, h("span", {}, "Langues de travail acceptées")),
    h("div", { class: "puces", style: { marginTop: "8px" } }, LANGUES.map(l => puce(l, p.langues.includes(l), () => basculerDans(p.langues, l)))),
    h("p", { style: { color: "var(--muted)", fontSize: "12.5px", margin: "10px 0 0" } }, "L'agent respecte le niveau de langue écrit dans ton CV et ta fiche candidat : il ne prétendra jamais un niveau supérieur."));

  // 5. pistes
  const bascule = (cle, titre, sous) => h("div", { class: "bascule", role: "switch", tabindex: 0, "aria-checked": String(p.pistes[cle]),
    onclick: () => { p.pistes[cle] = !p.pistes[cle]; marquerModifie(); rendre(); },
    onkeydown: e => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); e.currentTarget.click(); } } },
    h("div", {}, h("b", {}, titre), h("small", {}, sous)), h("span", { class: "interrupteur" }));
  const s5 = section(6, "Types de pistes", "Ce que l'agent a le droit de te proposer.",
    h("div", { class: "bascules" },
      bascule("offres", "Offres publiées avec adresse mail", "Tu valides, le mail part en un clic"),
      bascule("portails", "Offres via portail ou formulaire", "Lettre préparée, tu postules toi-même"),
      bascule("spontanees", "Candidatures spontanées", "Entreprises sans offre, adresse publiée sur leur site")),
    h("div", { class: "champ", style: { marginTop: "20px" } }, h("span", {}, "Taille d'entreprise")),
    h("div", { class: "puces", style: { marginTop: "8px" } }, TAILLES.map(t => puce(t, p.tailles.includes(t), () => basculerDans(p.tailles, t)))));

  // 6. consignes
  const exclusions = h("textarea", { class: "input", style: { minHeight: "80px" }, oninput: e => { p.exclusions = e.target.value; marquerModifie(); } }); exclusions.value = p.exclusions;
  const consignes = h("textarea", { class: "input", style: { minHeight: "100px" }, placeholder: "Ex. Privilégie les intégrateurs de taille moyenne. Évite les postes de nuit. Mets en avant mon projet de supervision d'eau potable…", oninput: e => { p.consignes = e.target.value; marquerModifie(); } }); consignes.value = p.consignes;
  const curseur = (cle, lib, min, max, unite) => h("div", { class: "curseur" },
    h("div", { class: "haut" }, h("span", {}, lib), h("b", {}, `${p[cle]} ${unite}`)),
    h("input", { type: "range", min, max, value: p[cle], oninput: e => { p[cle] = +e.target.value; e.target.closest(".curseur").querySelector("b").textContent = `${p[cle]} ${unite}`; marquerModifie(); } }));
  const s6 = section(7, "Consignes & rythme", "Précise ce qu'il faut éviter et comment l'agent doit travailler.",
    h("label", { class: "champ" }, h("span", {}, "À exclure"), exclusions),
    h("label", { class: "champ", style: { marginTop: "14px" } }, h("span", {}, "Consignes libres pour l'agent"), consignes),
    h("div", { style: { display: "grid", gap: "18px", marginTop: "20px" } },
      curseur("par_session", "Candidatures préparées par recherche (maximum)", 1, 20, "par session"),
      curseur("plafond_jour", "Plafond d'envois par jour (anti-spam, relances comprises)", 1, 50, "par jour")));

  const tete = pageTete("Profil & critères", "L'agent relit ces critères au début de chaque recherche.");
  const bandeau = !E.profil.verifie ? h("div", { class: "alerte info", style: { marginBottom: "16px" } }, h("b", {}, ic("etincelle"), "Bienvenue !"),
    "J'ai prérempli ton profil à partir de ton CV et de notre échange. Vérifie chaque section puis clique « Enregistrer ».") : null;
  return [tete, bandeau, h("div", { class: "sections" }, s0, s1, s2, s3, s4, s5, s6)];
}

async function sauverProfil(btn) {
  const r = await faire(btn, () => api("/api/profil", brouillonProfil), null);
  if (r) { profilModifie = false; brouillonProfil = structuredClone(r.profil); toast("Critères enregistrés. L'agent les utilisera à la prochaine recherche."); await charger(); }
}

/* ================================================================ réglages */

function carteMessagerie() {
  const m = MSG();
  const f = m.fournisseur || "manuel";
  const choix = (cle, titre, sous) => h("button", { type: "button", class: "choix-msg", "aria-pressed": String(f === cle),
    onclick: e => faire(e.currentTarget, () => api("/api/messagerie/choisir", { fournisseur: cle }), null) },
    h("b", {}, titre), h("small", {}, sous));
  const etatReleve = h("small", {}, `${E.envoyes_aujourdhui}/${E.plafond} envois aujourd'hui · réponses relevées ${ilYa(E.boite?.derniere_releve)}`);
  const erreurReleve = E.boite?.erreur ? h("div", { class: "alerte" }, h("b", {}, ic("alerte"), "Relève des réponses"), E.boite.erreur) : null;

  // Microsoft 365 (compte de l'école)
  let panneauMs;
  if (!m.microsoft_configure) {
    panneauMs = h("div", { class: "alerte info" }, h("b", {}, ic("cle"), "En attente de l'accord de l'école"),
      `La connexion à ton compte ${m.ecole || "de l'école"} demande un identifiant d'application que le service informatique doit créer une fois pour toute la classe. En attendant, prépare tes mails dans Outlook avec le bouton « Préparer dans Outlook » de chaque candidature.`);
  } else if (m.microsoft_connecte) {
    panneauMs = h("div", { style: { display: "grid", gap: "12px" } },
      h("div", { class: "connecte" }, h("div", { class: "rond" }, ic("check")), h("div", {}, h("b", {}, m.adresse || "Compte connecté"), etatReleve)),
      m.erreur_microsoft ? h("div", { class: "alerte" }, h("b", {}, ic("alerte"), "Connexion Microsoft"), m.erreur_microsoft, " ",
        h("a", { href: "/auth/microsoft/debut" }, "Se reconnecter")) : null, erreurReleve,
      h("div", {}, h("button", { class: "btn danger", onclick: async e => {
        if (await confirmer({ titre: "Déconnecter ton compte de l'école ?", texte: "Stage Agent n'aura plus accès à ta boîte. Tu pourras te reconnecter à tout moment.", ok: "Déconnecter", danger: true, icone: "cle" }))
          faire(e.target.closest("button"), () => api("/api/messagerie/microsoft/deconnecter"), "Compte déconnecté");
      } }, "Déconnecter")));
  } else {
    panneauMs = h("div", { style: { display: "grid", gap: "10px" } },
      h("p", { style: { margin: 0, color: "var(--text-2)" } }, `Tu te connectes sur la page Microsoft de ${m.ecole || "ton école"}, comme pour Outlook. Aucun mot de passe n'est enregistré par Stage Agent, et tu peux couper l'accès à tout moment.`),
      h("div", {}, h("a", { class: "btn primaire", href: "/auth/microsoft/debut" }, ic("cle"), "Se connecter avec Microsoft")));
  }

  // Gmail
  const adresse = h("input", { class: "input", type: "email", value: m.gmail_adresse || "", placeholder: "prenom.nom@gmail.com", autocomplete: "username" });
  const mdp = h("input", { class: "input", type: "password", placeholder: "xxxx xxxx xxxx xxxx", autocomplete: "new-password", spellcheck: "false" });
  const panneauGmail = m.gmail_pret
    ? h("div", { style: { display: "grid", gap: "12px" } },
        h("div", { class: "connecte" }, h("div", { class: "rond" }, ic("check")), h("div", {}, h("b", {}, m.gmail_adresse), etatReleve)), erreurReleve,
        h("div", {}, h("button", { class: "btn danger", onclick: async e => {
          if (await confirmer({ titre: "Déconnecter Gmail ?", texte: "Le mot de passe d'application sera effacé. Tu pourras le reconnecter à tout moment.", ok: "Déconnecter", danger: true, icone: "cle" }))
            faire(e.target.closest("button"), () => api("/api/gmail/deconnecter"), "Gmail déconnecté");
        } }, "Déconnecter")))
    : h("div", {},
        h("ol", { class: "etapes-gmail" },
          h("li", {}, h("span", {}, "Active la ", lienExterne("https://myaccount.google.com/signinoptions/twosv", "validation en deux étapes"), " sur ton compte Google.")),
          h("li", {}, h("span", {}, "Crée un ", lienExterne("https://myaccount.google.com/apppasswords", "mot de passe d'application"), " nommé « Stage Agent ». Google affiche 16 lettres.")),
          h("li", {}, h("span", {}, "Colle-les ci-dessous. Il sert seulement à envoyer tes candidatures et à lire les réponses, et tu peux le révoquer à tout moment."))),
        h("div", { class: "form-gmail" },
          h("label", { class: "champ" }, h("span", {}, "Adresse Gmail"), adresse),
          h("label", { class: "champ" }, h("span", {}, "Mot de passe d'application"), mdp),
          h("div", {}, h("button", { class: "btn primaire", onclick: e => faire(e.currentTarget, () => api("/api/gmail/connecter", { adresse: adresse.value, mot_de_passe: mdp.value }), "Gmail connecté : l'envoi en un clic est actif") }, ic("cle"), "Tester et connecter")),
          h("small", { style: { color: "var(--muted)" } }, "Stocké uniquement sur ton ordinateur, dans un dossier privé de l'app (jamais dans Documents, jamais sauvegardé).")));

  const panneaux = {
    microsoft: panneauMs, gmail: panneauGmail,
    manuel: h("p", { style: { margin: 0, color: "var(--text-2)" } }, "Stage Agent n'envoie rien : le bouton « Préparer dans Outlook » de chaque candidature ouvre le mail tout prêt et le dossier des pièces jointes. Tu envoies, puis tu cliques « Envoyée à la main ». Les réponses se notent dans Suivi."),
  };
  return h("div", { class: "carte pad" }, h("h3", {}, "Messagerie"),
    h("p", { class: "desc" }, "Les mails partent de ta boîte, uniquement quand tu cliques « Confirmer l'envoi ». L'app relit ta boîte toutes les 15 minutes, en lecture seule, pour repérer les réponses des entreprises : le reste de tes mails n'est jamais enregistré."),
    h("div", { class: "choix-messagerie" },
      choix("microsoft", "Compte de l'école", "Outlook / Microsoft 365"),
      choix("gmail", "Gmail", "Mot de passe d'application"),
      choix("manuel", "Manuel", "Tu envoies toi-même")),
    h("div", { style: { marginTop: "16px" } }, panneaux[f]));
}

function vueReglages() {
  const gmail = carteMessagerie();

  const recherche = h("div", { class: "carte pad" }, h("h3", {}, "Recherche par l'agent"),
    h("p", { class: "desc" }, "L'agent est Claude : il cherche sur le web, vérifie les adresses publiées et rédige les lettres au format de ta lettre modèle."),
    h("div", { style: { display: "grid", gap: "10px" } },
      h("div", { class: "ligne-info" }, h("span", { class: "k" }, "À la demande"), h("span", {}, "Bouton « Lancer une recherche » de l'accueil.")),
      h("div", { class: "ligne-info" }, h("span", { class: "k" }, "Automatique"), h("span", {}, "Tous les jours vers 8 h, par une tâche planifiée Claude (l'app Claude doit être ouverte ; sinon elle tourne au prochain lancement). Elle prépare d'abord les dossiers d'entretien en attente.",
        h("br"), h("button", { class: "btn petit", style: { marginTop: "8px" }, onclick: e => programmerRecherche(e.currentTarget) }, ic("calendrier"), "Programmer avec Claude"))),
      h("div", { class: "ligne-info" }, h("span", { class: "k" }, "Version"), h("span", {}, E.version === "dev" ? "Version de développement" : `Stage Agent ${E.version}`,
        E.version === "dev" ? null : h("button", { class: "btn petit fantome", style: { marginLeft: "8px" }, onclick: async e => {
          const b = e.currentTarget; b.disabled = true;
          try { localStorage.removeItem("stage-maj-masquee"); } catch (er) {}
          const m = await verifierMiseAJour(true); b.disabled = false;
          toast(!m || !m.derniere ? "Impossible de vérifier pour l'instant (connexion ?)." : m.disponible ? `Version ${m.derniere} disponible : voir le bandeau en haut.` : "Tu as la dernière version.", !m || !m.derniere);
        } }, "Vérifier les mises à jour"))),
      h("div", { class: "ligne-info" }, h("span", { class: "k" }, "Par session"), h("span", {}, `${E.profil.par_session} candidatures maximum (réglable dans Profil).`))));

  const fichiers = h("div", { class: "carte pad" }, h("h3", {}, "Documents"),
    h("p", { class: "desc" }, "Ton CV maître est la seule source de vérité. Si tu le modifies, ré-exporte le PDF dans documents/."),
    h("div", { class: "pjs" }, h("a", { class: "pj", href: "/fichier?chemin=" + encodeURIComponent(CAND().cv_pdf || "documents/CV.pdf"), target: "_blank" }, ic("fichier"), nomFichier(CAND().cv_pdf || "documents/CV.pdf"))));

  const sv = E.sauvegarde || {};
  const sauvegardes = h("div", { class: "carte pad" }, h("h3", {}, "Sauvegardes"),
    h("p", { class: "desc" }, "Chaque jour, une copie de tes candidatures, lettres, réponses et réglages est rangée sur ton ordinateur (les 14 dernières sont gardées). Ton mot de passe Gmail n'y est jamais copié."),
    h("div", { class: "ligne-info" }, h("span", { class: "k" }, "Dernière"), h("span", {}, sv.derniere ? `${fmtDate(sv.derniere)} · ${sv.taille_mo} Mo · ${sv.nombre} sauvegarde${sv.nombre > 1 ? "s" : ""}` : "Pas encore (la première se fait dans la minute qui suit le démarrage)")),
    h("div", { style: { display: "flex", gap: "8px", marginTop: "12px", flexWrap: "wrap" } },
      h("button", { class: "btn", onclick: e => faire(e.currentTarget, () => api("/api/sauvegarde/maintenant"), "Sauvegarde faite") }, ic("telecharger"), "Sauvegarder maintenant"),
      h("button", { class: "btn fantome", onclick: e => faire(e.currentTarget, () => api("/api/sauvegarde/ouvrir"), null) }, ic("fichier"), "Ouvrir le dossier")),
    h("small", { style: { display: "block", color: "var(--muted)", marginTop: "10px" } }, "Pour restaurer : stage sauvegarde restaurer <fichier.zip> (l'état actuel est d'abord sauvegardé)."));
  return [pageTete("Réglages", "Messagerie, recherche, documents et sauvegardes."), h("div", { style: { display: "grid", gap: "14px", maxWidth: "820px" } }, gmail, recherche, fichiers, sauvegardes)];
}

/* ================================================================ démarrage */

$("#btn-sauver").addEventListener("click", e => sauverProfil(e.currentTarget));
$("#btn-annuler").addEventListener("click", () => { profilModifie = false; brouillonProfil = structuredClone(E.profil); rendre(); });
window.addEventListener("beforeunload", e => { if (profilModifie) { e.preventDefault(); e.returnValue = ""; } });
window.addEventListener("focus", () => { if (["accueil", "suivi"].includes(route()) && !document.querySelector("dialog[open]")) charger(); });
charger();
verifierMiseAJour();
setInterval(() => verifierMiseAJour(), 3600 * 1000);
