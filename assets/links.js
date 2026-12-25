/*
 * Vazne download links: the only place to change them.
 * Used by /test/ and by the download buttons on the home pages (assets/testers.js reads it).
 *
 * - iosAppStore: the App Store page (live since 2026-11-13). The TestFlight and Android closed-testing links were
 *   removed on 2026-12-16 (owner: both stores are public; no beta sections on the site).
 * - The HTML keeps the same links as a fallback for visitors without JavaScript; after changing
 *   a link here, search the HTML for the old one (grep) and update it there too.
 */
window.VAZNE_LINKS = {
  // Android: Google Play (production since 2026-12-16) + the direct APK. Myket / Cafe Bazaar: later.
  androidStore: 'https://play.google.com/store/apps/details?id=com.vazne.app',
  // Direct download for anyone who can't reach Google Play (Iran). The file lives in this repo under /download/;
  // replace it (and the name here and in test/index.html) with each new Android build. Keep only the newest file.
  androidApk: '/download/vazne-2.2.0.apk',

  // iPhone
  iosAppStore: 'https://apps.apple.com/app/id6815885757',

  // The download page itself (/test/, kept so old links and QR codes still work). The QR code on /test/ is a fixed picture of this address:
  // if it ever changes, regenerate it with `python3 tools/make_qr.py` and paste the SVG.
  testerPage: 'https://vazne.app/test/',
};
