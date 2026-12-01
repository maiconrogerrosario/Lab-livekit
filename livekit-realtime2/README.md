# LiveKit SFU + OpenAI Realtime 2 + teste por microfone

Ambiente local para desenvolvimento com:

- LiveKit Server atuando como SFU WebRTC;
- Redis;
- worker LiveKit Agents em Python;
- OpenAI `gpt-realtime-2`;
- página local para testar o microfone pelo navegador.

## Requisitos

- Docker Desktop;
- Docker Compose;
- uma chave válida da OpenAI;
- portas locais 7880, 7881, 8080 e UDP 50000–50100 livres.

## 1. Configure o ambiente

Copie `.env.example` para `.env`.

### Windows PowerShell

```powershell
Copy-Item .env.example .env
notepad .env
```

### Linux/macOS

```bash
cp .env.example .env.example
```

Preencha:

```env
OPENAI_API_KEY=sk-sua-chave
```

## 2. Suba os containers

```bash
docker compose up --build
```

Para executar em segundo plano:

```bash
docker compose up --build -d
```

## 3. Teste pelo microfone

Abra:

```text
http://localhost:8080
```

Clique em **Conectar microfone**, autorize o uso do microfone e fale.

O fluxo é:

```text
Navegador
   │ áudio WebRTC
   ▼
LiveKit SFU
   │ sala LiveKit
   ▼
Worker LiveKit Agents
   │ WebSocket/API
   ▼
OpenAI gpt-realtime-2
```

## 4. Verifique os logs

Todos os serviços:

```bash
docker compose logs -f
```

Somente o SFU:

```bash
docker compose logs -f livekit
```

Somente o agente:

```bash
docker compose logs -f agent
```

## 5. Verifique o estado

```bash
docker compose ps
```

Teste do servidor web:

```text
http://localhost:8080/health
```

Teste da porta de sinalização do LiveKit:

```text
http://localhost:7880
```

Uma resposta simples ou erro HTTP nessa porta já confirma que o processo está
escutando; a conexão real do cliente ocorre por WebSocket.

## 6. Parar

```bash
docker compose down
```

Para apagar também o volume do Redis:

```bash
docker compose down -v
```

## Problemas comuns

### O navegador não solicita o microfone

Use exatamente `http://localhost:8080`. Navegadores permitem `getUserMedia`
em `localhost`, mesmo sem HTTPS.

### O agente não entra na sala

Confira:

```bash
docker compose logs -f agent
```

Verifique se `.env` contém `OPENAI_API_KEY` e se os três serviços usam:

```env
LIVEKIT_API_KEY=devkey
LIVEKIT_API_SECRET=secret
```

Esses valores precisam corresponder aos valores de `livekit.yaml`.

### Sem áudio no Windows

Autorize o navegador em:

```text
Configurações do Windows → Privacidade e segurança → Microfone
```

Também confirme que Docker Desktop está usando o backend WSL 2.

### Erro de modelo

Confirme que sua conta tem acesso a:

```env
OPENAI_REALTIME_MODEL=gpt-realtime-2
```

Para isolar um problema de acesso ao modelo, altere temporariamente para:

```env
OPENAI_REALTIME_MODEL=gpt-realtime
```

### Conecta, mas o áudio não passa

Libere no firewall local:

- TCP 7880;
- TCP 7881;
- UDP 50000–50100.

Este compose é para teste local. Para acesso externo, use domínio, TLS, `wss://`,
IP público corretamente anunciado e, quando necessário, TURN.
