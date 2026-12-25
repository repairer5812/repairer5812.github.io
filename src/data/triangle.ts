/** 삼각형 도구의 계산. 화면과 분리해 둔다. a는 왼쪽 변, b는 오른쪽 변, c는 밑변. */
const FLOOR = 200, CENTER = 240, WIDTH = 440, HEIGHT = 180;

export const isTriangle = (a: number, b: number, c: number) => a + b > c && a + c > b && b + c > a;

export function describeTriangle(a: number, b: number, c: number) {
  const [x, y, z] = [a, b, c].sort((m, n) => m - n);
  if (isTriangle(a, b, c)) return `${x} + ${y} = ${x + y}, 가장 긴 변 ${z}보다 깁니다. 삼각형이 됩니다.`;
  return `${x} + ${y} = ${x + y}, 가장 긴 변 ${z}${x + y === z ? '과 길이가 같습니다' : '보다 짧습니다'}. 삼각형이 되지 않습니다.`;
}

export function layoutTriangle(a: number, b: number, c: number) {
  const closed = isTriangle(a, b, c);
  // 꼭짓점의 밑변 방향 위치. 닫히지 않으면 두 변을 밑변 쪽으로 눕혀 어긋난 모양을 보여 준다.
  const px = (a * a + c * c - b * b) / (2 * c);
  const h = closed ? Math.sqrt(Math.max(0, a * a - px * px)) : 0;
  const lean = 0.35;
  const endA = closed ? { x: px, y: h } : { x: a * Math.cos(lean), y: a * Math.sin(lean) };
  const endB = closed ? { x: px, y: h } : { x: c - b * Math.cos(lean), y: b * Math.sin(lean) };
  const minX = Math.min(0, endA.x, endB.x), maxX = Math.max(c, endA.x, endB.x);
  const k = Math.min(WIDTH / (maxX - minX), HEIGHT / Math.max(endA.y, endB.y, 1), 40);
  const shift = CENTER - ((minX + maxX) / 2) * k;
  const at = (p: { x: number; y: number }) => ({ x: +(shift + p.x * k).toFixed(1), y: +(FLOOR - p.y * k).toFixed(1) });
  return { closed, left: at({ x: 0, y: 0 }), right: at({ x: c, y: 0 }), endA: at(endA), endB: at(endB), ra: +(a * k).toFixed(1), rb: +(b * k).toFixed(1) };
}
