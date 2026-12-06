# Padding Oracle Attacks

## Padding Oracles (CBC)

The server leaks whether a decrypted ciphertext's padding is valid (verbose error, different status code, body, or timing). In CBC, tamper the previous block until the current block has valid padding, which leaks that block's intermediate value; XOR with the real previous block to get a plaintext byte. Recurse byte-by-byte, then block-by-block, to decrypt (or forge) without the key. Not TLS-specific, any mishandled padding.

Identify: a custom cookie like `user=<base64 ciphertext>`; tampering it and hitting `/admin` returns a distinct error ("Invalid Padding").

PadBuster:

```sh
apt install padbuster
# decrypt the sample
padbuster http://IP/admin "<b64sample>" 16 -encoding 0 -cookies "user=<b64sample>"
# forge/encrypt a chosen plaintext, then set it as the cookie
padbuster http://IP/admin "<b64sample>" 16 -encoding 0 -cookies "user=<b64sample>" -plaintext "user=admin"
```

Block size: try 16 (AES), then 8. `-encoding 0` = base64. `-cookies` / `-post` for the injection point. `-usebody` to inspect the body, or `-error 'Invalid Padding'` to define the oracle. Also the Burp extension "Padding Oracle Hunter".

Prevent: AEAD (AES-GCM, ChaCha20-Poly1305) authenticates before decrypting; generic error + identical behaviour/timing on failure; never roll your own crypto.

---

## POODLE (SSL 3.0)

Padding oracle on SSLv3. Its padding only fixes the last byte (pad length); other pad bytes are arbitrary and unauthenticated. MitM forces the victim to send a full padding block, tampers the last block; if the pad length stays valid the MAC check passes (no MAC error), leaking an intermediate byte. Recurse to decrypt. Requires MitM + ability to force victim requests.

## BEAST (TLS 1.0)

Predictable CBC IV in TLS 1.0. Inject chosen plaintext so only one byte of a block is unknown, then brute it; repeat. Needs a same-origin-policy bypass, so hard in practice.

## Bleichenbacher (RSA PKCS#1 v1.5)

Oracle on RSA PKCS#1 v1.5 padding validity (verbose error or timing). Adaptive chosen ciphertexts recover the plaintext (the premaster/session key). In TLS 1.2 only when an RSA key-exchange cipher suite is used.

## DROWN (SSL 2.0)

A cross-protocol Bleichenbacher that uses an SSLv2 server (weak export ciphers + old OpenSSL bugs) to break connections to a server sharing the key. Needs many captured connections.

---

## Tools (TLS-Breaker)

Java collection, needs JDK 11:

```sh
apt install maven
git clone https://github.com/tls-attacker/TLS-Breaker && cd TLS-Breaker
mvn clean install -DskipTests=true          # build needs JDK 11 (update-alternatives --list java)
java -jar apps/poodle-1.0.1.jar -connect IP:PORT                    # POODLE detect
java -jar apps/bleichenbacher-1.0.1.jar -pcap ./bb.pcap             # detect
java -jar apps/bleichenbacher-1.0.1.jar -pcap ./bb.pcap -executeAttack   # recover premaster secret
nmap -p 443 --script ssl-poodle,ssl-heartbleed IP
```

Bleichenbacher returns the padded premaster secret; the PMS is the final 48 bytes (first 2 bytes = offered TLS version, `0303` for TLS 1.2, a sanity check). Decrypt the pcap in Wireshark with a key log file:

```
PMS_CLIENT_RANDOM <client_random> <premaster_secret>
```

`client_random` is the ClientHello Random field. Wireshark: Preferences > Protocols > TLS > (Pre)-Master-Secret log filename.

Prevent: disable SSLv3 / TLS 1.0 (`SSLProtocol -all +TLSv1.2 +TLSv1.3`), disable SSLv2 (DROWN), patch OpenSSL, don't reveal RSA padding validity.
