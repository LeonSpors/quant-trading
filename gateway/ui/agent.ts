import { secp256k1 } from "@noble/curves/secp256k1.js";
import { keccak_256 } from "@noble/hashes/sha3.js";
import { bytesToHex, hexToBytes } from "@noble/hashes/utils.js";

// Only the public address and an envelope for the offline key leave this browser.
export async function sealAgent(value: string, publicKey: string) {
  const raw = hexToBytes(value.trim().replace(/^0x/, ""));
  try {
    if (raw.length !== 32 || !publicKey) throw Error();
    const point = secp256k1.getPublicKey(raw, false);
    const agent = "0x" + bytesToHex(keccak_256(point.subarray(1)).slice(-20));
    const key = await crypto.subtle.importKey(
      "spki",
      Uint8Array.from(atob(publicKey), (c) => c.charCodeAt(0)),
      { name: "RSA-OAEP", hash: "SHA-256" },
      false,
      ["encrypt"],
    );
    const box = await crypto.subtle.encrypt(
      { name: "RSA-OAEP", label: new TextEncoder().encode(agent) },
      key,
      raw,
    );
    return { agent, box: btoa(String.fromCharCode(...new Uint8Array(box))) };
  } finally {
    raw.fill(0);
  }
}
