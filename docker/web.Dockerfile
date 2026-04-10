FROM node:22-bookworm-slim

ENV PNPM_HOME=/pnpm
ENV PATH=/pnpm:$PATH

WORKDIR /app

RUN corepack enable

CMD ["sh", "-lc", "pnpm install --frozen-lockfile && pnpm --filter @storyteller/web dev --hostname 0.0.0.0 --port 3000"]
