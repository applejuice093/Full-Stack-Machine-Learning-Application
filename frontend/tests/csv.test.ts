// Run with `npm test` (Node 22.18+/23.6+ strips TypeScript types natively).
import assert from "node:assert/strict";
import { test } from "node:test";

import { columnKind, missingCount, parseCsv } from "../src/lib/csv.ts";

test("parses quoted cells, escaped quotes and CRLF line endings", () => {
  const parsed = parseCsv('name,note\r\n"Smith, J","said ""hi"""\r\n', "q.csv");
  assert.deepEqual(parsed.headers, ["name", "note"]);
  assert.deepEqual(parsed.rows, [["Smith, J", 'said "hi"']]);
  assert.equal(parsed.rowCount, 1);
  assert.equal(parsed.columnCount, 2);
});

test("strips a UTF-8 byte-order mark from the first header", () => {
  const parsed = parseCsv("\uFEFFprice,rooms\n10,2\n", "bom.csv");
  assert.equal(parsed.headers[0], "price");
});

test("pads short rows and skips blank lines", () => {
  const parsed = parseCsv("a,b\n1\n\n2,3,\n", "short.csv");
  assert.deepEqual(parsed.rows, [["1", ""], ["2", "3"]]);
});

test("rejects rows with values past the last header", () => {
  assert.throws(() => parseCsv("a,b\n1,2\n3,4,5\n", "wide.csv"), /Row 3 has 3 values/);
});

test("rejects missing, blank and duplicate headers", () => {
  assert.throws(() => parseCsv("a,b\n", "x.csv"), /at least one data row/);
  assert.throws(() => parseCsv("a,\n1,2\n", "x.csv"), /needs a name/);
  assert.throws(() => parseCsv("a,a\n1,2\n", "x.csv"), /unique/);
});

test("columnKind matches the ML service number rules", () => {
  assert.equal(columnKind(["1", "-2", "+3"]), "number");
  assert.equal(columnKind([".5", "5.", "1e3", ""]), "number");
  assert.equal(columnKind(["1", "two"]), "text");
  assert.equal(columnKind(["", ""]), "text");
  assert.equal(missingCount(["", "1", ""]), 2);
});
