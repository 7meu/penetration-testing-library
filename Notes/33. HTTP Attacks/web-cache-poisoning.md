# Web Cache Poisoning

A cache (Varnish, Nginx, Squid, CDN) sits between client and server and serves responses by **cache key** (default: path + GET params + Host). Params in the key are **keyed**; everything else is **unkeyed**. Goal: inject a payload through an **unkeyed** input so the poisoned response is served to everyone who shares the keyed cache key. `X-Cache-Status: HIT/MISS` shows whether a response came from cache.

---

## Identifying Unkeyed Parameters

Change a parameter; if the response is unchanged and you get a cache HIT, it's unkeyed. Always use a **cache buster** (a unique value in a keyed param, e.g. `language=<random>`) so you never poison real users. In the lab `X-Cache-Status` confirms; in the real world rely on busters.

```http
GET /index.php?language=de&ref="><script>alert(1)</script> HTTP/1.1   # language keyed/buster, ref unkeyed & reflected
```

Unkeyed **headers** work the same (e.g. a reflected `X-Backend-Server`).

---

## Exploitation Vectors

- Reflected XSS -> delivered to every visitor, no interaction. Classic payload forces an admin to hit an admin-only action:
  ```js
  <script>var xhr=new XMLHttpRequest();xhr.open('GET','/admin.php?reveal_flag=1',true);xhr.withCredentials=true;xhr.send();</script>
  ```
- Unkeyed cookies: `consent=1`, `color=blue`, `language=en` forced on all users (noisy, usually noticed fast).
- DoS: if the cache strips the port from the Host before keying but the app reflects it in a redirect `Location`, poison `Host: site:1337` so everyone is redirected to a dead port.

---

## Getting the Poison Cached

The cache is usually already warm. `Cache-Control: no-cache` (or legacy `Pragma: no-cache`) can force a fresh fetch, but not a store. To store the poison, time the request just after expiry; use the response `Cache-Control` max-age and `Age` headers to compute when it expires.

---

## Advanced: Fat GET

A GET with a body. A misconfigured server parses body params and prefers them over the query string, but the cache keys only on the URL -> discrepancy. Works even when `ref` is keyed:

```http
GET /index.php?language=de HTTP/1.1
Host: fatget.wcp.htb
Content-Length: 142

ref="><script>var xhr=new XMLHttpRequest();xhr.open('GET','/admin.php?reveal_flag=1',true);xhr.withCredentials=true;xhr.send();</script>
```

(The body `Content-Length` must match exactly — a stray trailing newline is a common off-by-one that breaks it.)

## Advanced: Parameter Cloaking

Cache and server parse parameters differently. Bottle (CVE-2020-28473) treats `;` as a separator; the cache does not. Hide the cloaked param on an unkeyed param:

```http
GET /?language=en&a=b;language=de HTTP/1.1
# cache sees:  language=en (keyed) + a="b;language=de" (unkeyed)
# Bottle sees: language=en, a=b, language=de  -> last wins -> "de"
```

URL-encode every `;` inside the injected payload (it's the separator).

---

## Tools / Prevention

WCVS (Web-Cache-Vulnerability-Scanner) finds keyed/unkeyed params, headers, fat GET and cloaking, with an automatic cache buster:

```sh
./wcvs -u http://simple.wcp.htb/ -sp language=en -gr
```

Prevent: don't ship the default cache config; key every parameter that affects the response; disable fat GET; keep cache + server patched (parsing discrepancies cause cloaking); patch all client-side bugs even if "unexploitable" (caching can weaponise them); cache only static resources where feasible.
