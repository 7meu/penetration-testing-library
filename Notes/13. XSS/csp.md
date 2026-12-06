# Content-Security Policy (CSP)

Defense-in-depth against XSS, set via the `Content-Security-Policy` response header. The browser enforces directives that restrict where resources load and whether inline scripts run.

```http
Content-Security-Policy: script-src 'self' https://benignsite.htb
```

Common directives: `script-src`, `style-src`, `img-src`, `object-src`, `connect-src` (XHR/fetch targets), `default-src` (fallback), `frame-ancestors` (anti-clickjacking), `form-action`.

Values: `*`, `'none'`, `'self'`, `*.benignsite.htb`, `'unsafe-inline'`, `'unsafe-eval'`, `sha256-<hash>`, `nonce-<random>`.

Strict baseline:

```http
Content-Security-Policy: default-src 'none'; script-src 'self'; connect-src 'self'; img-src 'self'; style-src 'self'; frame-ancestors 'self'; form-action 'self';
```

Without `'unsafe-inline'`, inline scripts/handlers (`<script>`, `onerror=`, `javascript:`) are blocked, so move inline JS into external `'self'` files.

---

## Bypassing Weak CSPs

### JSONP (when a trusted origin offers a callback endpoint)
`script-src` allows e.g. `https://*.google.com`. A JSONP endpoint reflects a `callback` parameter into executable JS, so load it to run code:

```html
<script src="https://accounts.google.com/o/oauth2/revoke?callback=alert(1);"></script>
```

Endpoint list: the CSPBypass repo.

### 'self' + file upload
`script-src 'self'` looks safe, but if the app lets you upload arbitrary files, upload a `.js` (or a polyglot) and load it from the same origin:

```html
<script src="/uploads/avatar.jpg.js"></script>
```

Assessment is always CSP-plus-app-specific. Tools: Google CSP Evaluator, OWASP CSP Cheat Sheet.
