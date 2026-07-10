import { Module } from '@nestjs/common';

import { ProxyController } from './proxy/proxy.controller';

@Module({
  controllers: [ProxyController],
})
export class AppModule {}
