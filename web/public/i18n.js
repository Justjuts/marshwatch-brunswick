(function () {
  "use strict";

  const LANG_KEY = "marshwatch_lang";
  const STRESS_KEY = "marshwatch_stress_mode";

  const DICT = {
    en: {
      pageTitleHome: "MarshWatch & TideRoute — Resident Life Safety",
      pageTitleAdvisories: "Interactive Weather, Map & Route Console — MarshWatch & TideRoute",
      pageTitleOfficial: "Official Government Alerts & Compliance — MarshWatch & TideRoute",
      title: "MarshWatch & TideRoute",
      subtitle: "Resident safety, interactive location weather & official resources • Zero invented data",
      navHome: "Safety Home",
      navConsole: "Map & Weather Board",
      navOfficial: "Official Alerts & Laws",
      langBtn: "Français",
      stressLabel: "Stress & Readability Mode",
      stressCalmBtn: "Full View",
      stressHighBtn: "High Stress (Fast Action)",
      lifeSafetyBanner: "LIFE-SAFETY RULE: Never drive or walk through standing water or flooded roadways. Always check official local emergency alerts before moving.",
      govBadge: "Factual Parameters & Explicit Rules Only • Zero Invented Data",
      heroTitle: "Live Route Trace, Location Weather & Calm Decisions",
      heroCopy: "Click a zone card or open the console to view Country, City, GPS coordinates, 7-day weather canvas, Origin (O), Destination (D), and safe detours.",
      ctaConsole: "Open Map & Weather Board",
      ctaOfficial: "Official Government Alerts",
      ctaHealth: "Service Health JSON",
      zone1Title: "Zone 1 — Road Security",
      zone1Copy: "Evaluates rainfall (mm/hr) and tide status (NORMAL, HIGH_TIDE, KING_TIDE, FLOOD_STAGE, UNKNOWN) for flooded zones, tidal backflow, and hydroplaning.",
      zone1Cta: "Open Zone 1: Road Security ->",
      zone2Title: "Zone 2 — Map Trace & Practical Route",
      zone2Copy: "Displays Origin (O), Destination (D), route trace, higher/main corridors, segments to avoid, and estimated extra travel time.",
      zone2Cta: "Open Zone 2: Map Trace & Route ->",
      zone3Title: "Zone 3 — Idempotent Dual Dispatch",
      zone3Copy: "Prevents duplicate push and email dispatches sharing the same alert_id with zero personal data retention.",
      zone3Cta: "Open Zone 3: Dual Dispatch ->",
      truthHeading: "Honesty & Data Boundary",
      truthCopy: "Location weather uses Open-Meteo current & 7-day observations when reachable; flood rules use only entered rainfall and tide status. Zero invented data.",
      consoleTitle: "Location Reference, Interactive Weather & Safety Console",
      consoleSubtitle: "Country, city, GPS coordinates, 7-day interactive weather canvas & practical route trace",
      formHeading: "Origin, Destination, Map Trace & Local Weather",
      lblAlertId: "Alert ID",
      lblZone: "Corridor / Marsh Zone",
      lblOrigin: "Origin Coordinates (lat, lon)",
      lblDestination: "Destination Coordinates (lat, lon)",
      lblRain: "Rainfall (mm/hr)",
      lblTide: "Tide Status",
      btnPickOrigin: "Map Click: Set Origin (O)",
      btnPickDest: "Map Click: Set Destination (D)",
      btnFetchWeather: "Refresh Location & 7-Day Weather",
      btnApplyRain: "Apply Selected Day Rain (mm/hr)",
      btnSubmit: "Evaluate Safety, Route & Dual Dispatch",
      btnReset: "Reset",
      mapHint: "Origin (O), Destination (D) and route trace are shown on the map. Click map to move active point.",
      mapFallback: "Map tiles unavailable offline; Origin (O), Destination (D) coordinates and trace stay active.",
      locCountryLabel: "Country",
      locCityLabel: "City / Area",
      locRefLabel: "GPS Reference",
      metricWind: "Wind",
      metricPrecip: "Precipitation",
      metricHumidity: "Humidity",
      feelsLikeLabel: "Feels like",
      weatherUnavailable: "Live forecast unreachable right now; no data invented. Enter rainfall manually or retry.",
      defaultAlertId: "BWK-TANTRAMAR-01",
      defaultZone: "Tantramar Marsh Corridor, Sackville NB",
      defaultOrigin: "45.8977, -64.3683",
      defaultDestination: "45.8542, -64.2891",
      outHeading: "Immediate Action Summary",
      outSecurityLabel: "Zone 1 — Road Security",
      outRouteLabel: "Zone 2 — Practical Route",
      outAvoidLabel: "Segments to Avoid",
      outExtraTimeLabel: "Estimated Extra Travel Time",
      outDispatchLabel: "Zone 3 — Idempotent Dual Dispatch",
      noneItem: "None listed for entered parameters",
      minutesSuffix: "min",
      dedupTrue: "deduplicated (already dispatched for this Alert ID)",
      dedupFalse: "dispatched (first dispatch for this Alert ID)",
      diagFlooded: "Flooded zones risk",
      diagBackflow: "Tidal backflow risk",
      diagHydro: "Hydroplaning risk",
      yesLabel: "YES",
      noLabel: "NO",
      offTitle: "Official Government Alerts & Compliance Framework",
      offSubtitle: "Authoritative Canadian & New Brunswick portals • International, Canadian & Google Policy alignment",
      offEmergencyBox: "EMERGENCY CALLS (CANADA / NEW BRUNSWICK): Dial 911 for immediate life-threatening emergencies. Call 511 inside New Brunswick for live road conditions, or 1-888-561-4048 for River Watch updates.",
      offSourcesHeading: "Authoritative Government Sources (Canada & New Brunswick)",
      offSrc1Title: "Environment and Climate Change Canada — NB Weather Alerts",
      offSrc1Desc: "Official 24/7 severe weather warnings, watches, rainfall advisories, and storm alerts for New Brunswick.",
      offSrc2Title: "New Brunswick 511 — Live Road Conditions & Closures",
      offSrc2Desc: "Provincial highway conditions, flooded road closures, ferry advisories, and live traffic cameras.",
      offSrc3Title: "Government of New Brunswick — River Watch & NBEMO",
      offSrc3Desc: "Flood forecasting, water level advisories, flood hazard maps (GeoNB), and Emergency Measures Organization updates.",
      offSrc4Title: "Fisheries and Oceans Canada — Tides, Currents & Water Levels",
      offSrc4Desc: "Official tidal predictions and water level stations (including Sackville / Tantramar and Bay of Fundy).",
      offSrc5Title: "Environment Canada Wateroffice — Real-Time Hydrometric Data",
      offSrc5Desc: "Live river discharge and water level gauge measurements across Canadian watersheds.",
      offSrc6Title: "Public Safety Canada — Get Prepared (Floods & Emergencies)",
      offSrc6Desc: "Federal emergency preparedness instructions before, during, and after flood events.",
      offOpenLink: "Open Official Portal ->",
      offComplianceHeading: "Legal, International & Google Policy Alignment",
      offCanLawTitle: "1. Canadian & New Brunswick Legislation",
      offCanLaw1: "PIPEDA (Personal Information Protection and Electronic Documents Act): Strict data minimization; zero PII stored in logs or dispatch tables.",
      offCanLaw2: "New Brunswick RTIPPA (Right to Information and Protection of Privacy Act): Public-interest transparency with 24-hour automatic retention expiry.",
      offCanLaw3: "Accessible Canada Act & WCAG 2.1 AA: High-contrast palette, >= 48px touch targets, semantic landmarks, and keyboard focus indicators.",
      offCanLaw4: "Emergency Management Act & Non-Impersonation: Clearly distinguishes decision-support guidance from statutory government emergency orders.",
      offIntlLawTitle: "2. International Standards & Frameworks",
      offIntlLaw1: "UNDRR Sendai Framework for Disaster Risk Reduction: Actionable, plain-language early risk communication designed for high-stress comprehension.",
      offIntlLaw2: "GDPR Principles (EU 2016/679): Purpose limitation, data minimization, storage limitation (24h TTL), and cryptographic hashing of alert keys.",
      offIntlLaw3: "ISO/IEC 27001 & 27701 Hygiene: HTTPS TLS transport, input sanitization, strict CSP/security headers, and non-destructive versioned backups.",
      offGoogleTitle: "3. Google Policy & YMYL Safety Standards",
      offGoogle1: "Google AI Principles: Built for human safety and social benefit, accountable human oversight, transparency, and zero deceptive representation.",
      offGoogle2: "Google Search YMYL (Your Money or Your Life) Quality Standards: Direct attribution and outbound links to primary government authorities without fabricating sensor data.",
      offGoogle3: "Google Developer & Map Tile Policies: Compliant attribution, rate-safe tile providers, and transparent open-data usage."
    },
    fr: {
      pageTitleHome: "MarshWatch & TideRoute — Sécurité vitale des habitants",
      pageTitleAdvisories: "Tableau Météo Interactif, Carte & Itinéraires — MarshWatch & TideRoute",
      pageTitleOfficial: "Alertes Officielles & Conformité — MarshWatch & TideRoute",
      title: "MarshWatch & TideRoute",
      subtitle: "Sécurité des habitants, tableau météo & sources officielles • Zéro donnée inventée",
      navHome: "Accueil sécurité",
      navConsole: "Tableau Météo & Carte",
      navOfficial: "Alertes Officielles & Lois",
      langBtn: "English",
      stressLabel: "Mode stress et lisibilité",
      stressCalmBtn: "Vue complète",
      stressHighBtn: "Stress élevé (Action rapide)",
      lifeSafetyBanner: "CONSIGNE VITALE : Ne traversez jamais une route inondée ou de l'eau stagnante à pied ou en véhicule. Vérifiez toujours les alertes officielles locales avant de bouger.",
      govBadge: "Paramètres factuels et règles explicites uniquement • Zéro donnée inventée",
      heroTitle: "Tracé d'itinéraire visible, météo par localisation et décisions calmes",
      heroCopy: "Cliquez sur une zone ou ouvrez la console pour visualiser Pays, Ville, références GPS, tableau météo canvas 7 jours, Origine (O), Destination (D) et itinéraires sûrs.",
      ctaConsole: "Ouvrir le tableau météo et carte",
      ctaOfficial: "Consulter les alertes officielles",
      ctaHealth: "État du service (JSON)",
      zone1Title: "Zone 1 — Sécurité routière",
      zone1Copy: "Évalue les précipitations (mm/h) et l'état de marée (NORMAL, HIGH_TIDE, KING_TIDE, FLOOD_STAGE, UNKNOWN) pour signaler zones inondées, refoulement et aquaplanage.",
      zone1Cta: "Ouvrir Zone 1 : Sécurité routière ->",
      zone2Title: "Zone 2 — Tracé carte & itinéraire pratique",
      zone2Copy: "Affiche Origine (O), Destination (D) et le tracé sur la carte, propose des axes plus élevés ou principaux, liste les tronçons à éviter et estime le temps supplémentaire.",
      zone2Cta: "Ouvrir Zone 2 : Tracé & itinéraire ->",
      zone3Title: "Zone 3 — Envoi double idempotent",
      zone3Copy: "Évite les doublons de notification push et de courriel partageant le même alert_id sans conserver de données personnelles.",
      zone3Cta: "Ouvrir Zone 3 : Envoi double ->",
      truthHeading: "Règle d'honnêteté et limite des données",
      truthCopy: "La météo utilise les observations et prévisions Open-Meteo lorsqu'accessibles ; les règles routières utilisent uniquement les précipitations et marées saisies. Zéro donnée inventée.",
      consoleTitle: "Références géographiques, Tableau Météo Interactif & Sécurité",
      consoleSubtitle: "Pays, ville, références GPS, scène météo canvas 7 jours et tracé d'itinéraire",
      formHeading: "Origine, Destination, Carte et Météo par Localisation",
      lblAlertId: "Identifiant d'alerte (Alert ID)",
      lblZone: "Zone de marais / corridor",
      lblOrigin: "Coordonnées Origine (lat, lon)",
      lblDestination: "Coordonnées Destination (lat, lon)",
      lblRain: "Précipitations (mm/h)",
      lblTide: "État de la marée",
      btnPickOrigin: "Clic carte : Origine (O)",
      btnPickDest: "Clic carte : Destination (D)",
      btnFetchWeather: "Actualiser lieu & météo 7 jours",
      btnApplyRain: "Appliquer pluie du jour sélectionné (mm/h)",
      btnSubmit: "Évaluer sécurité, itinéraire et envoi double",
      btnReset: "Réinitialiser",
      mapHint: "Les repères Origine (O), Destination (D) et le tracé s'affichent sur la carte. Cliquez pour déplacer le point actif.",
      mapFallback: "Tuiles cartographiques indisponibles hors ligne ; Origine (O), Destination (D) et tracé restent actifs.",
      locCountryLabel: "Pays",
      locCityLabel: "Ville / Zone",
      locRefLabel: "Référence GPS",
      metricWind: "Vent",
      metricPrecip: "Précipitations",
      metricHumidity: "Humidité",
      feelsLikeLabel: "Ressenti",
      weatherUnavailable: "Prévisions indisponibles pour le moment ; aucune donnée n'est inventée. Saisissez les mm/h ou réessayez.",
      defaultAlertId: "BWK-TANTRAMAR-01",
      defaultZone: "Marais de Tantramar, Sackville NB",
      defaultOrigin: "45.8977, -64.3683",
      defaultDestination: "45.8542, -64.2891",
      outHeading: "Synthèse d'action immédiate",
      outSecurityLabel: "Zone 1 — Sécurité routière",
      outRouteLabel: "Zone 2 — Itinéraire pratique",
      outAvoidLabel: "Tronçons à éviter",
      outExtraTimeLabel: "Temps supplémentaire estimé avant départ",
      outDispatchLabel: "Zone 3 — Envoi double idempotent",
      noneItem: "Aucun élément signalé pour les paramètres saisis",
      minutesSuffix: "min",
      dedupTrue: "dédupliqué (déjà envoyé pour cet Alert ID)",
      dedupFalse: "envoyé (premier envoi pour cet Alert ID)",
      diagFlooded: "Zones inondées",
      diagBackflow: "Refoulement",
      diagHydro: "Aquaplanage",
      yesLabel: "OUI",
      noLabel: "NON",
      offTitle: "Alertes Officielles Gouvernementales & Conformité",
      offSubtitle: "Portails officiels du Canada et du Nouveau-Brunswick • Conformité internationale, canadienne et Google Policy",
      offEmergencyBox: "NUMÉROS D'URGENCE (CANADA / NOUVEAU-BRUNSWICK) : Composez le 911 en cas de danger immédiat pour la vie. Composez le 511 au Nouveau-Brunswick pour l'état des routes en direct, ou le 1-888-561-4048 pour le programme Surveillance des cours d'eau.",
      offSourcesHeading: "Sources Gouvernementales Officielles (Canada & Nouveau-Brunswick)",
      offSrc1Title: "Environnement et Changement climatique Canada — Alertes météo NB",
      offSrc1Desc: "Avertissements météorologiques officiels 24h/24, veilles, bulletins de pluie abondante et alertes de tempête au Nouveau-Brunswick.",
      offSrc2Title: "Nouveau-Brunswick 511 — État des routes et fermetures en direct",
      offSrc2Desc: "Conditions routières provinciales, fermetures de routes inondées, traversiers et caméras de circulation en direct.",
      offSrc3Title: "Gouvernement du Nouveau-Brunswick — Surveillance des cours d'eau & OMU",
      offSrc3Desc: "Prévisions d'inondation, avis de niveau d'eau, cartes des zones inondables (GéoNB) et bulletins de l'Organisation des mesures d'urgence.",
      offSrc4Title: "Pêches et Océans Canada — Marées, courants et niveaux d'eau",
      offSrc4Desc: "Prédictions officielles des marées et stations de niveaux d'eau (incluant Sackville / Tantramar et la baie de Fundy).",
      offSrc5Title: "Service météorologique du Canada (Wateroffice) — Données hydrométriques",
      offSrc5Desc: "Mesures en temps réel des débits et niveaux des cours d'eau dans les bassins versants canadiens.",
      offSrc6Title: "Sécurité publique Canada — Préparez-vous (Inondations & urgences)",
      offSrc6Desc: "Consignes fédérales officielles avant, pendant et après une inondation.",
      offOpenLink: "Ouvrir le portail officiel ->",
      offComplianceHeading: "Optimisation selon les Lois Canadiennes, Internationales et Google Policy",
      offCanLawTitle: "1. Lois Canadiennes et du Nouveau-Brunswick",
      offCanLaw1: "LPRPDE / PIPEDA (Loi sur la protection des renseignements personnels) : Minimisation stricte des données ; aucune donnée personnelle conservée.",
      offCanLaw2: "LRB / NB RTIPPA (Loi sur le droit à l'information et la protection de la vie privée) : Transparence d'intérêt public et expiration automatique après 24 heures.",
      offCanLaw3: "Loi canadienne sur l'accessibilité & WCAG 2.1 AA : Contrastes élevés, zones tactiles >= 48 px, structure sémantique et navigation au clavier.",
      offCanLaw4: "Loi sur la gestion des urgences : Distinction explicite entre aide à la décision et ordres statutaires des autorités publiques.",
      offIntlLawTitle: "2. Normes et Lois Internationales",
      offIntlLaw1: "Cadre de Sendai de l'ONU (UNDRR) : Communication claire et compréhensible des risques précoces en situation de stress.",
      offIntlLaw2: "Principes du RGPD (UE 2016/679) : Limitation des finalités, minimisation, rétention limitée (24 h) et hachage cryptographique des clés d'alerte.",
      offIntlLaw3: "Hygiène ISO/IEC 27001 & 27701 : Transport HTTPS TLS, validation stricte des entrées, en-têtes de sécurité et sauvegardes horodatées non destructives.",
      offGoogleTitle: "3. Google Policy et Standards de Sécurité YMYL",
      offGoogle1: "Google AI Principles : Sécurité humaine, bénéfice social, supervision humaine responsable, transparence et absence de représentation trompeuse.",
      offGoogle2: "Standards Google Search YMYL (Your Money or Your Life) : Renvoi direct vers les sources gouvernementales primaires faisant autorité sans inventer de mesures.",
      offGoogle3: "Politiques Développeurs & Cartographie : Attribution conforme, fournisseurs de tuiles autorisés et transparence des données ouvertes."
    }
  };

  function getLang() {
    try {
      const saved = localStorage.getItem(LANG_KEY);
      if (saved === "fr" || saved === "en") return saved;
    } catch (_) {}
    return "fr";
  }

  function getStressMode() {
    try {
      const saved = localStorage.getItem(STRESS_KEY);
      if (saved === "high" || saved === "calm") return saved;
    } catch (_) {}
    return "high";
  }

  function applyStressMode(mode) {
    const clean = mode === "calm" ? "calm" : "high";
    try { localStorage.setItem(STRESS_KEY, clean); } catch (_) {}
    document.body.setAttribute("data-stress", clean);
    const calmBtn = document.getElementById("stressCalmBtn");
    const highBtn = document.getElementById("stressHighBtn");
    if (calmBtn) calmBtn.classList.toggle("mode-active", clean === "calm");
    if (highBtn) highBtn.classList.toggle("mode-active", clean === "high");
    const jsonEl = document.getElementById("jsonOutput");
    if (jsonEl) jsonEl.hidden = clean === "high";
  }

  function applyLang(lang) {
    const clean = lang === "en" ? "en" : "fr";
    document.documentElement.lang = clean;
    try { localStorage.setItem(LANG_KEY, clean); } catch (_) {}
    const strings = DICT[clean];
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (key && Object.prototype.hasOwnProperty.call(strings, key)) {
        el.textContent = strings[key];
      }
    });
    const pageTitleKey = document.body.getAttribute("data-page-title");
    if (pageTitleKey && strings[pageTitleKey]) {
      document.title = strings[pageTitleKey];
    }
    document.dispatchEvent(new CustomEvent("marshwatch:langchange", { detail: { lang: clean, strings } }));
  }

  document.addEventListener("DOMContentLoaded", () => {
    applyLang(getLang());
    applyStressMode(getStressMode());
    const langBtn = document.getElementById("langBtn");
    if (langBtn) langBtn.addEventListener("click", () => applyLang(getLang() === "fr" ? "en" : "fr"));
    const calmBtn = document.getElementById("stressCalmBtn");
    if (calmBtn) calmBtn.addEventListener("click", () => applyStressMode("calm"));
    const highBtn = document.getElementById("stressHighBtn");
    if (highBtn) highBtn.addEventListener("click", () => applyStressMode("high"));
  });

  window.MarshWatchI18n = {
    getLang,
    applyLang,
    getStressMode,
    applyStressMode,
    t(key) {
      const lang = getLang();
      return (DICT[lang] && DICT[lang][key]) || DICT.fr[key] || key;
    }
  };
})();
