# NoSQL Injection (MongoDB)

---

## Basics

Connect with mongosh (default port 27017):

```sh
mongosh mongodb://127.0.0.1:27017
```

```javascript
show databases
use academy                 // switch to / create on first write
show collections

db.apples.insertOne({type: "Granny Smith", price: 0.65})
db.apples.insertMany([{type: "Pink Lady", price: 0.90}])

db.apples.find({type: "Granny Smith"})          // match
db.apples.find({})                              // all documents
db.apples.find({}).sort({price: -1}).limit(2)   // sort desc, cap results

db.apples.updateOne({type: "Granny Smith"}, {$set: {price: 1.99}})
db.apples.updateMany({}, {$inc: {price: 1}})
db.apples.remove({price: {$lt: 0.8}})
```

---

## Query Operators

| Operator | Meaning | Example |
|---|---|---|
| `$eq` `$ne` | equal / not equal | `type: {$ne: "x"}` |
| `$gt` `$gte` `$lt` `$lte` | comparisons | `price: {$gt: 0.3}` |
| `$in` `$nin` | in / not in array | `type: {$in: ["a","b"]}` |
| `$and` `$or` `$nor` `$not` | logical | `$or: [{a:1},{b:2}]` |
| `$regex` | regex match | `type: {$regex: /^G.*/}` |
| `$where` | JavaScript expression | `$where: 'this.price < 0.7'` |

`$where` runs server-side JavaScript. That is the basis for Server-Side JavaScript Injection (see `server-side-js.md`).

---

## Injection Classes

- In-band: results come back on the same channel, so we dump data directly.
- Blind: no direct results, we infer from how the server responds.
  - Boolean: the query is forced true or false and the response differs.
  - Time-based: force the server to wait to signal true or false.
