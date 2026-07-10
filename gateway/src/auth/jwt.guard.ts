import { CanActivate, ExecutionContext, Injectable, UnauthorizedException } from '@nestjs/common';
import { Request } from 'express';
import * as jwt from 'jsonwebtoken';

import { config } from '../config';
import { isPublic } from './public-paths';

@Injectable()
export class JwtGuard implements CanActivate {
  canActivate(context: ExecutionContext): boolean {
    const request = context.switchToHttp().getRequest<Request>();

    if (isPublic(request.method, request.path)) {
      return true;
    }

    const header = request.headers.authorization;

    if (!header || !header.startsWith('Bearer ')) {
      throw new UnauthorizedException('Missing token');
    }

    try {
      const payload = jwt.verify(header.slice(7), config.jwtSecret, {
        algorithms: ['HS256'],
      }) as jwt.JwtPayload;

      if (payload.type !== 'access') {
        throw new Error('Se esperaba un token de tipo "access"');
      }
    } catch (error) {
      throw new UnauthorizedException(
        error instanceof Error ? error.message : 'Invalid token',
      );
    }

    // La denylist de logout vive en el servicio cripto, que re-verifica el
    // token (defensa en profundidad): el borde solo corta lo evidentemente inválido.
    return true;
  }
}
