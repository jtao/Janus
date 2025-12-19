// Helper to generate PKCE challenge and verifier
export async function generatePKCE() {
  const verifier = generateRandomString();
  const challenge = await pkceChallengeFromVerifier(verifier);
  return { verifier, challenge };
}

function generateRandomString() {
  const array = new Uint32Array(56 / 2);
  window.crypto.getRandomValues(array);
  return Array.from(array, dec2hex).join('');
}

function dec2hex(dec: number) {
  return ('0' + dec.toString(16)).substr(-2);
}

async function pkceChallengeFromVerifier(v: string) {
  const encoder = new TextEncoder();
  const data = encoder.encode(v);
  const hash = await window.crypto.subtle.digest('SHA-256', data);
  return base64UrlEncode(hash);
}

function base64UrlEncode(buffer: ArrayBuffer) {
    return btoa(String.fromCharCode(...new Uint8Array(buffer)))
        .replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
