# Session Puzzling & Weak Session IDs

Sessions add context to stateless HTTP. Stateful tokens (`PHPSESSID`) map to server-side `$_SESSION` data (`/var/lib/php/sessions/sess_<id>`, e.g. `Username|s:8:"testuser";Active|b:1;`); stateless tokens (JWT) carry signed data in the token. Session puzzling is a bug class from improper handling or reuse of session variables.

---

## Weak Session IDs

Session IDs need >= 16 bytes of randomness and >= 64 bits of entropy (OWASP).

Short / small-charset IDs -> brute force:

```sh
crunch 4 4 "abcdefghijklmnopqrstuvwxyz1234567890" -o wordlist.txt
ffuf -u http://host/profile.php -b 'sessionID=FUZZ' -w wordlist.txt -fc 302 -t 10
```

Low entropy / fixed characters -> Burp Sequencer: send the login request, capture 1000+ tokens, Analyze for effective entropy and which character positions are fixed.

---

## Session Puzzling

### Insecure default value
Logout sets `user_id = 0` instead of destroying the session. If `0` is a valid (admin) id: log in, log out, hit `/profile.php` -> admin.

### Common session variable — auth bypass
Password-reset phase 1 stores the username in the **same** session variable that auth checks. So: Forgot Password -> enter `admin` -> go straight to `/profile.php`. `reset_1.php` set `$_SESSION['Username']='admin'` and `profile.php` only checks that it's set.

### Premature session population — auth bypass
Login sets `$_SESSION['Username']` / `Active` **before** verifying the password, clearing them only on the redirect to `/login.php?failed=1`. So: submit a bad login for `admin`, **drop the 302 redirect**, then hit `/profile.php` -> admin.

### Shared phase variable across flows — account takeover
Registration and password-reset both track progress in the same `$_SESSION['Phase']`, and each step only checks `Phase`. Skip the reset's security question:

1. `reset_1.php` with `admin` (sets reset user + `Phase=2`)
2. walk registration phase 1 -> 2 (bumps the shared `Phase`)
3. `GET /reset_3.php` -> set admin's new password, security question never answered

(This is the 154.57.164.70 lab from earlier: reset admin to phase 2, take registration to phase 3, jump back to `reset_3`. The login-MFA bypass there uses the same shared-step idea applied *after* login phase 1, then browse straight to the gated page.)

---

## Prevention

- Destroy the session on logout (`session_unset()` + `session_destroy()`), never reset to a default like `0`.
- One session variable = one purpose; do not reuse across login / reset / register.
- Track auth with a dedicated `is_logged_in` flag, and populate session variables only **after** a process completes and all prerequisites pass (no premature population).
- Secure session IDs: >= 16 bytes, >= 64 bits entropy.
