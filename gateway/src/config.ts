import 'dotenv/config';

function requiredEnv(name: string): string {
  const value = process.env[name];

  if (value === undefined || value === '') {
    throw new Error(`Environment variable "${name}" is required`);
  }

  return value;
}

function requiredSecret(name: string, minLength: number): string {
  const value = requiredEnv(name);

  if (value.length < minLength) {
    throw new Error(`Environment variable "${name}" must be at least ${minLength} characters long`);
  }

  return value;
}

export const config = {
  port: parseInt(process.env.PORT ?? '3000', 10),
  cryptoUrl: process.env.CRYPTO_URL ?? 'http://localhost:8000',
  // Mismo secreto que el servicio cripto: el gateway verifica el JWT en el borde
  jwtSecret: requiredSecret('JWT_SECRET', 32),
  // Token con el que el gateway se autentica ante el servicio cripto (RS-14)
  serviceToken: requiredSecret('SERVICE_TOKEN', 32),
  corsOrigin: process.env.CORS_ORIGIN ?? 'http://localhost:3001',
};
