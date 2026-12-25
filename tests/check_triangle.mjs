// 써 보는 도구의 계산 검사: node --experimental-strip-types tests/check_triangle.mjs
import assert from 'node:assert/strict';
import { describeTriangle, isTriangle, layoutTriangle } from '../src/data/triangle.ts';
assert.equal(isTriangle(3, 4, 5), true);
assert.equal(isTriangle(2, 3, 5), false);
assert.match(describeTriangle(2, 3, 5), /길이가 같습니다\. 삼각형이 되지 않습니다/);
let n = 0;
for (let a = 1; a <= 9; a++) for (let b = 1; b <= 9; b++) for (let c = 1; c <= 9; c++) {
  const g = layoutTriangle(a, b, c);
  assert.equal(g.closed, isTriangle(a, b, c));
  assert.match(describeTriangle(a, b, c), g.closed ? /됩니다\.$/ : /되지 않습니다\.$/);
  for (const p of [g.left, g.right, g.endA, g.endB]) assert.ok(p.x >= 15 && p.x <= 465 && p.y >= 15 && p.y <= 205, `${a},${b},${c} 화면 밖 ${JSON.stringify(p)}`);
  const len = (p, q) => Math.hypot(p.x - q.x, p.y - q.y);
  assert.ok(Math.abs(len(g.left, g.endA) / a - len(g.right, g.endB) / b) < 0.3, `${a},${b},${c} 비율`);
  n++;
}
console.log(`triangle: ${n} cases ok`);
