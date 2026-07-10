import 'reflect-metadata';

import { NestFactory } from '@nestjs/core';
import { NestExpressApplication } from '@nestjs/platform-express';

import { AppModule } from './app.module';
import { config } from './config';

const SECURITY_HEADERS: Record<string, string> = {
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'DENY',
  'Referrer-Policy': 'no-referrer',
};

// Rate limiting básico en el borde para /auth (fuerza bruta)
const RATE_WINDOW_MS = 60_000;
const RATE_LIMIT_REQUESTS = 20;
const rateBuckets = new Map<string, number[]>();

async function bootstrap() {
  // Sin body parser: el gateway reenvía el cuerpo crudo (incluye multipart)
  const app = await NestFactory.create<NestExpressApplication>(AppModule, {
    bodyParser: false,
  });

  app.enableCors({
    origin: config.corsOrigin,
    methods: ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'],
    allowedHeaders: ['Authorization', 'Content-Type'],
  });

  app.use((req: any, res: any, next: () => void) => {
    for (const [name, value] of Object.entries(SECURITY_HEADERS)) {
      res.setHeader(name, value);
    }

    if (req.path.startsWith('/auth')) {
      const now = Date.now();
      const ip: string = req.ip ?? 'unknown';
      const bucket = (rateBuckets.get(ip) ?? []).filter((t) => now - t < RATE_WINDOW_MS);

      if (bucket.length >= RATE_LIMIT_REQUESTS) {
        res.status(429).json({ detail: 'Demasiadas peticiones, intente más tarde' });

        return;
      }

      bucket.push(now);
      rateBuckets.set(ip, bucket);
    }

    next();
  });

  await app.listen(config.port);

  console.log(`Gateway escuchando en :${config.port} → ${config.cryptoUrl}`);
}

bootstrap();
