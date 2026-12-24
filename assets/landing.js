const videoTranslations = {
  "de": {
    "kicker": "Vorschau · 30 Sekunden · ohne Ton",
    "title": "MyDocuBox 2.0 im Überblick",
    "description": "Die Vorschau zeigt die kommende Version 2.0, die noch nicht im App Store verfügbar ist: Dokumente erfassen, per OCR suchen, mit Tags und Archiv organisieren und deine Daten selbst verwalten.",
    "languageLabel": "Videosprache",
    "videoLabel": "MyDocuBox 2.0 – deutsches Vorschauvideo",
    "download": "Video als MP4 öffnen"
  },
  "en": {
    "kicker": "Preview · 30 seconds · no sound",
    "title": "MyDocuBox 2.0 at a glance",
    "description": "Preview the forthcoming version 2.0, not yet available on the App Store: capture documents, search with OCR, organize using tags and archives, and stay in control of your data.",
    "languageLabel": "Video language",
    "videoLabel": "MyDocuBox 2.0 – English preview video",
    "download": "Open MP4 video"
  },
  "tr": {
    "kicker": "Ön gösterim · 30 saniye · sessiz",
    "title": "MyDocuBox 2.0'a kısa bir bakış",
    "description": "Bu ön gösterim, henüz App Store’da sunulmayan 2.0 sürümünü tanıtıyor: belgelerini tara veya ekle, OCR ile ara, etiketlerle ve arşivle düzenle, verilerini kendin yönet.",
    "languageLabel": "Video dili",
    "videoLabel": "MyDocuBox 2.0 – Türkçe tanıtım videosu",
    "download": "Videoyu MP4 olarak aç"
  }
};

function setVideoLang(lang, updateUrl = false) {
  if (!Object.prototype.hasOwnProperty.call(videoTranslations, lang)) return;
  const t = videoTranslations[lang];
  const video = document.getElementById("promo-video");
  const source = `${video.dataset.sourcePrefix}mydocubox-${lang}.mp4`;
  if (video.getAttribute("src") !== source) {
    video.pause();
    video.setAttribute("poster", `${video.dataset.sourcePrefix}mydocubox-${lang}.jpg`);
    video.setAttribute("src", source);
    video.load();
  }
  document.getElementById("preview-copy").lang = lang;
  document.getElementById("preview-kicker").textContent = t.kicker;
  document.getElementById("preview-title").textContent = t.title;
  document.getElementById("preview-description").textContent = t.description;
  document.getElementById("preview-language-label").textContent = t.languageLabel;
  video.lang = lang;
  video.setAttribute("aria-label", t.videoLabel);
  const download = document.getElementById("preview-download");
  download.href = source;
  download.lang = lang;
  download.textContent = t.download;
  document.querySelectorAll("[data-video-lang]").forEach(button => {
    button.setAttribute("aria-pressed", String(button.dataset.videoLang === lang));
  });
  if (updateUrl) {
    const url = new URL(window.location.href);
    url.searchParams.set("video", lang);
    history.replaceState(null, "", url);
  }
}

document.querySelectorAll("[data-video-lang]").forEach(button => {
  button.addEventListener("click", () => setVideoLang(button.dataset.videoLang, true));
});

const siteLang = document.documentElement.lang;
const params = new URLSearchParams(location.search);
const legacyLang = params.get("lang");
const languageLink = Array.from(document.querySelectorAll("[data-site-lang]")).find(link => link.dataset.siteLang === legacyLang);
// Legacy language query links remain usable; canonical pages themselves never auto-redirect by browser locale.
if (languageLink && legacyLang !== siteLang) {
  const target = new URL(languageLink.href);
  params.delete("lang");
  target.search = params.toString();
  target.hash = location.hash;
  location.replace(target.href);
} else {
  try { localStorage.setItem("mydocubox_lang", siteLang === "tr" ? "en" : siteLang); } catch (_) { /* storage may be unavailable */ }
  const paramVideo = params.get("video");
  const browserLocale = (navigator.language || "").toLowerCase();
  const initialVideo = Object.prototype.hasOwnProperty.call(videoTranslations, paramVideo) ? paramVideo :
    (siteLang === "de" && !legacyLang && browserLocale.startsWith("tr") ? "tr" : siteLang);
  setVideoLang(initialVideo);
}
