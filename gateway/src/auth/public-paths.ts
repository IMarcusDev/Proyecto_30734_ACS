// Rutas que el gateway deja pasar sin JWT (espejo de las públicas del servicio
// cripto). Todo lo demás exige un access token válido en el borde; el servicio
// cripto vuelve a verificarlo (Zero Trust: verificación explícita en cada capa).

const PUBLIC_EXACT: Array<[method: string, path: string]> = [
  ['POST', '/auth/'],
  ['POST', '/auth/refresh'],
  ['POST', '/auth/forgot-password'],
  ['POST', '/auth/reset-password'],
  ['POST', '/users/'],
  ['GET', '/cert/ca'],
  ['GET', '/cert/crl'],
  ['GET', '/health'],
];

const PUBLIC_PREFIX: Array<[method: string, prefix: string]> = [
  ['GET', '/verify/'],
];

export function isPublic(method: string, path: string): boolean {
  const normalized = path !== '/' && path.endsWith('/') === false && wantsSlash(path)
    ? `${path}/`
    : path;

  if (PUBLIC_EXACT.some(([m, p]) => m === method && (p === path || p === normalized))) {
    return true;
  }

  return PUBLIC_PREFIX.some(([m, p]) => m === method && path.startsWith(p));
}

function wantsSlash(path: string): boolean {
  return path === '/auth' || path === '/users';
}
