// ─────────────────────────────────────────────────────────────
//  STEP 1: paste your Firebase web config between the braces.
//  Firebase console → ⚙ Project settings → General → Your apps → Web app → Config
//  (These values are safe to be public. Never paste a "service account" file here.)
// ─────────────────────────────────────────────────────────────
window.MOTHERLODE_CONFIG = {
  firebase: {
    apiKey: "AIzaSyD2eNh8r_8J0UkOtG76KBZ5imrP_3cUSyY",
    authDomain: "motherlode-game.firebaseapp.com",
    databaseURL: "https://motherlode-game-default-rtdb.asia-southeast1.firebasedatabase.app",
    projectId: "motherlode-game",
    storageBucket: "motherlode-game.firebasestorage.app",
    messagingSenderId: "820207588044",
    appId: "1:820207588044:web:3aebb5e09d559cca9fe869"
  },

  // Where the multiplayer referee runs. Keep it the same as functions/settings.json.
  region: "asia-southeast1",

  // Leave empty when you use Firebase Cloud Functions.
  // Only fill this in if you host the referee somewhere else, for example "https://my-referee.onrender.com"
  refereeUrl: "https://motherlode-khf2.onrender.com/"
};
