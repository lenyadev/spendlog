/** Длительность анимации: 0, если в системе включено «уменьшить движение» */
export function dur(ms: number): number {
  const reduced =
    typeof matchMedia === 'function' &&
    matchMedia('(prefers-reduced-motion: reduce)').matches;
  return reduced ? 0 : ms;
}
