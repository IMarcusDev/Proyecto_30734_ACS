import { describe, expect, it } from 'vitest';

import { isPublic } from './public-paths';

describe('isPublic', () => {
  it('permite las rutas públicas exactas', () => {
    expect(isPublic('POST', '/auth/')).toBe(true);
    expect(isPublic('POST', '/auth/refresh')).toBe(true);
    expect(isPublic('POST', '/auth/forgot-password')).toBe(true);
    expect(isPublic('POST', '/auth/reset-password')).toBe(true);
    expect(isPublic('POST', '/users/')).toBe(true);
    expect(isPublic('GET', '/cert/ca')).toBe(true);
    expect(isPublic('GET', '/cert/crl')).toBe(true);
    expect(isPublic('GET', '/health')).toBe(true);
  });

  it('normaliza la barra final para /auth y /users', () => {
    expect(isPublic('POST', '/auth')).toBe(true);
    expect(isPublic('POST', '/users')).toBe(true);
  });

  it('permite el prefijo público del portal de verificación', () => {
    expect(isPublic('GET', '/verify/123')).toBe(true);
    expect(isPublic('GET', '/verify/abc-def-456')).toBe(true);
  });

  it('exige token en rutas protegidas', () => {
    expect(isPublic('GET', '/document/')).toBe(false);
    expect(isPublic('POST', '/cert/')).toBe(false);
    expect(isPublic('GET', '/audit/')).toBe(false);
  });

  it('rechaza el método incorrecto sobre una ruta pública', () => {
    expect(isPublic('GET', '/auth/')).toBe(false);
    expect(isPublic('POST', '/verify/123')).toBe(false);
    expect(isPublic('DELETE', '/cert/ca')).toBe(false);
  });
});
