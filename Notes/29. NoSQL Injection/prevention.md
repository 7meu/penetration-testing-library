# Preventing NoSQL Injection

Root cause: user input reaches the query unsanitised. MongoDB has no parameterised queries like SQL, so fixes are manual.

---

## Cast to String and Validate

MongoDB is strongly typed (`1 != "1"`), so casting input to a string makes operator-array payloads like `email[$ne]=x` collapse to the literal string "Array" and fail.

```php
$query = new MongoDB\Driver\Query(array(
    "email"    => strval($_POST['email']),
    "password" => strval($_POST['password'])
));
```

Add format validation on top:

```php
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) { /* reject */ }
if (!preg_match('/^[a-z0-9\{\}]+$/i', $trackingNum)) { /* reject */ }
```

---

## Rewrite $where Queries

Casting does not help `$where`, because that exploit uses no arrays. Replace the JavaScript query with normal operators:

```php
// vulnerable
$q = array('$where' => 'this.username === "' . $_POST['username'] . '" && ...');

// fixed
$query = new MongoDB\Driver\Query(array(
    'username' => strval($_POST['username']),
    'password' => md5($_POST['password'])
));
```

Only use `$where` when nothing else can express the query, and disable server-side JavaScript evaluation if you never need it (it is on by default).

---

## Rules of Thumb

1. Never use raw user input. Allowlist acceptable values.
2. Avoid JavaScript expressions. Most queries work with normal operators.
