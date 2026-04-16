FROM mcr.microsoft.com/dotnet/sdk:latest

WORKDIR /app

COPY . .

RUN dotnet publish src/SecureBank/SecureBank.csproj -c Release -o /app/publish

EXPOSE 5000

CMD ["dotnet", "/app/publish/SecureBank.dll"]
