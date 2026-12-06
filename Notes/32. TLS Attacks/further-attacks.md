# Further TLS Attacks

## SSL Stripping

Instead of breaking TLS, a MitM keeps the victim on plain HTTP. The attacker holds the HTTPS connection to the server and relays plaintext HTTP to the victim, reading everything (credentials, payment data). From the server's side all traffic is TLS; the victim's side is cleartext.

### MitM via ARP spoofing

```sh
apt install dsniff
sysctl -w net.ipv4.ip_forward=1
arpspoof -i <iface> -t <victim> <host>     # tell victim we are the host
arpspoof -i <iface> -t <host> <victim>     # tell host we are the victim
```

bettercap alternative:

```
set arp.spoof.targets <victim>
set arp.spoof.internal true
arp.spoof on          # arp.spoof off restores the victim's ARP cache automatically
```

Verify with `arp` on the victim (impersonated IP now maps to the attacker's MAC).

Prevent: HSTS (`Strict-Transport-Security: max-age=31536000; includeSubDomains`) forces HTTPS; the HSTS preload list covers even the first visit.

---

## Direct Cryptographic Attacks

- LUCKY13: timing difference because the CBC MAC computation includes the (incorrect) padding bytes, a padding-oracle-like timing side channel. Prefer AEAD cipher suites.
- SWEET32: birthday collision against 64-bit block ciphers (e.g. 3DES); needs hundreds of GB over one long-lived connection. Fix with TLS 1.3 (no short-block ciphers).
- FREAK: MitM tricks a vulnerable client/server into negotiating weak `RSA_EXPORT` cipher suites, then factors the short export key. Servers must not offer EXPORT ciphers.

---

## Downgrade Attacks

Force a weaker TLS version or cipher, then break that weaker configuration.

- Cipher-suite rollback (SSL 2.0): the cipher list in the handshake is not MAC-protected, so a MitM strips it down to export ciphers. SSL 3.0 and all TLS versions fix this by MACing the handshake's final message.
- TLS version downgrade: a MitM repeatedly drops/fails handshakes so older browsers fall back (TLS 1.2 -> 1.1 -> ...). POODLE and FREAK chain a downgrade to reach SSL 3.0 / export ciphers.

Prevent: remove support for old TLS/SSL versions entirely.
