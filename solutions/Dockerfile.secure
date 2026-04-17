# ============================================================
# Dockerfile SECURISE - version corrigee
# Multi-stage build, image slim, utilisateur non-root
# ============================================================

# Stage 1 : Build
FROM mcr.microsoft.com/dotnet/sdk:8.0-alpine AS build
WORKDIR /src

COPY src/SecureBank/SecureBank.csproj ./
RUN dotnet restore

COPY src/SecureBank/ ./
RUN dotnet publish -c Release -o /app/publish --no-restore

# Stage 2 : Runtime
FROM mcr.microsoft.com/dotnet/aspnet:8.0-alpine AS runtime

LABEL maintainer="security-team@securebank.local"
LABEL version="2.0.0"

ENV ASPNETCORE_ENVIRONMENT=Production \
    DOTNET_RUNNING_IN_CONTAINER=true

WORKDIR /app

# Utilisateur non-root
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

COPY --from=build /app/publish ./

RUN chown -R appuser:appgroup /app

USER appuser

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://localhost:5000/api/health || exit 1

CMD ["dotnet", "SecureBank.dll"]
