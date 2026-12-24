const videoTranslations = {{video_translations}};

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
