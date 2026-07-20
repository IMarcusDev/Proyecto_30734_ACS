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
  jwtSecret: requiredSecret('JWT_SECRET', 32),
  serviceToken: requiredSecret('SERVICE_TOKEN', 32),
  corsOrigin: process.env.CORS_ORIGIN ?? 'http://localhost:3001',
};
