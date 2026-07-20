import { ExecutionContext, UnauthorizedException } from '@nestjs/common';
import * as jwt from 'jsonwebtoken';
import { beforeAll, describe, expect, it } from 'vitest';

let JwtGuard: typeof import('./jwt.guard').JwtGuard;
let config: typeof import('../config').config;

beforeAll(async () => {
  ({ JwtGuard } = await import('./jwt.guard'));
  ({ config } = await import('../config'));
});

function contextFor(
  method: string,
  path: string,
  headers: Record<string, string> = {},
): ExecutionContext {
  const request = { method, path, headers };

  return {
    switchToHttp: () => ({ getRequest: () => request }),
  } as unknown as ExecutionContext;
}

function sign(payload: object): string {
  return jwt.sign(payload, config.jwtSecret, { algorithm: 'HS256' });
}

describe('JwtGuard', () => {
  it('deja pasar las rutas públicas sin token', () => {
    expect(new JwtGuard().canActivate(contextFor('GET', '/verify/1'))).toBe(true);
    expect(new JwtGuard().canActivate(contextFor('POST', '/auth/'))).toBe(true);
  });

  it('rechaza una ruta protegida sin cabecera Authorization', () => {
    expect(() => new JwtGuard().canActivate(contextFor('GET', '/document/'))).toThrow(
      UnauthorizedException,
    );
  });

  it('acepta un access token válido', () => {
    const token = sign({ sub: '1', role: 'firmante', type: 'access' });

    expect(
      new JwtGuard().canActivate(
        contextFor('GET', '/document/', { authorization: `Bearer ${token}` }),
      ),
    ).toBe(true);
  });

  it('rechaza un token de tipo refresh en el borde', () => {
    const token = sign({ sub: '1', role: 'firmante', type: 'refresh' });

    expect(() =>
      new JwtGuard().canActivate(
        contextFor('GET', '/document/', { authorization: `Bearer ${token}` }),
      ),
    ).toThrow(UnauthorizedException);
  });

  it('rechaza un token corrupto o firmado con otro secreto', () => {
    const foreign = jwt.sign({ sub: '1', type: 'access' }, 'z'.repeat(40), {
      algorithm: 'HS256',
    });

    expect(() =>
      new JwtGuard().canActivate(
        contextFor('GET', '/document/', { authorization: 'Bearer basura' }),
      ),
    ).toThrow(UnauthorizedException);

    expect(() =>
      new JwtGuard().canActivate(
        contextFor('GET', '/document/', { authorization: `Bearer ${foreign}` }),
      ),
    ).toThrow(UnauthorizedException);
  });
});
