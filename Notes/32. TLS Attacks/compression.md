# TLS Compression Attacks (CRIME & BREACH)

## Compression Background

- HTTP-level: `Content-Encoding` (gzip, br, zstd, deflate) compresses the HTTP **body** only (HTTP/1.1). HTTP/2 compresses headers separately with HPACK.
- TLS-level: compresses the entire application-layer data **including headers**, negotiated in the handshake, invisible to Burp. Removed in TLS 1.3.

Burp auto-unpacks compressed responses (disable that option to see the raw compressed data). LZ77: replaces a repeated string with a back-reference `<distance, length>` within a sliding window, this ratio leak is what both attacks exploit.

---

## CRIME (TLS compression)

Compressed size leaks secrets, including the session cookie in the headers. Needs MitM + ability to force victim requests (JS), and knowledge of the cookie name and value length. Append a query parameter with the same name as the cookie; when a guessed char matches the real value, compression shrinks the ciphertext. Brute the value left-to-right.

```
GET /x?sess=aXXXXX HTTP/1.1
Cookie: sess=abcdef      # 'sess=a' now back-references -> smaller ciphertext => 'a' is correct
```

## BREACH (HTTP compression)

Same idea at the HTTP-body level (gzip), so it targets secrets reflected in the body (e.g. CSRF tokens), not header cookies. Requires a reflected value in the response.

---

## Prevention

Disable TLS compression (CRIME) and HTTP compression (BREACH). Up-to-date servers/libraries are already patched.
