import { All, Controller, Get, Req, Res, UseGuards } from '@nestjs/common';
import axios from 'axios';
import { Request, Response } from 'express';

import { JwtGuard } from '../auth/jwt.guard';
import { config } from '../config';

// Cabeceras hop-by-hop que no deben reenviarse
const HOP_BY_HOP = new Set([
  'connection', 'keep-alive', 'proxy-authenticate', 'proxy-authorization',
  'te', 'trailer', 'transfer-encoding', 'upgrade', 'host', 'content-length',
]);

@Controller()
export class ProxyController {
  @Get('health')
  health() {
    return { status: 'ok', upstream: config.cryptoUrl };
  }

  @All('*path')
  @UseGuards(JwtGuard)
  async proxy(@Req() req: Request, @Res() res: Response): Promise<void> {
    const headers: Record<string, string> = {};

    for (const [name, value] of Object.entries(req.headers)) {
      if (!HOP_BY_HOP.has(name) && typeof value === 'string') {
        headers[name] = value;
      }
    }

    // Zero Trust (RS-14): el gateway se autentica ante el servicio cripto;
    // el JWT del usuario se propaga tal cual para la autorización RBAC/RLS.
    headers['x-service-token'] = config.serviceToken;
    headers['x-forwarded-for'] = req.ip ?? '';

    try {
      const upstream = await axios.request({
        method: req.method,
        url: `${config.cryptoUrl}${req.originalUrl}`,
        headers,
        data: req,
        responseType: 'stream',
        validateStatus: () => true,
        maxRedirects: 0,
      });

      res.status(upstream.status);

      for (const [name, value] of Object.entries(upstream.headers)) {
        if (!HOP_BY_HOP.has(name.toLowerCase()) && typeof value === 'string') {
          res.setHeader(name, value);
        }
      }

      upstream.data.pipe(res);
    } catch {
      // Manejo unificado: el detalle interno no se filtra al cliente
      res.status(502).json({ detail: 'Servicio criptográfico no disponible' });
    }
  }
}
