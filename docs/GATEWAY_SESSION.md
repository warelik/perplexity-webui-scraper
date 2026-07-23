# Gateway session store (fork)

Этот fork добавляет **stub API key** (`API_KEYS`) поверх локального **encrypted session store**, чтобы клиенты (CPA / MCP / Devin) не держали сырой Perplexity session token в конфигах.

Upstream: [henrique-coder/perplexity-webui-scraper](https://github.com/henrique-coder/perplexity-webui-scraper)  
Fork: [warelik/perplexity-webui-scraper](https://github.com/warelik/perplexity-webui-scraper)

> **English tip:** Clients send a static gateway key (default `123456`). The real Perplexity session JWT stays in the encrypted CLI store and is resolved server-side.

## Модель: `API_KEYS` vs session store

| Слой | Что это | Где живёт |
|------|---------|-----------|
| Gateway stub key | Статический ключ для клиентов | Env `API_KEYS` (CSV), default `123456` |
| Session token | Настоящий Perplexity JWT (`eyJ…`) | Encrypted store CLI (`token set`) |

Порядок разрешения Bearer:

1. Если значение есть в `API_KEYS` → берётся токен из `load_token()` (store).
2. Если значение начинается с `eyJ` → используется как session token as-is.
3. Иначе → `401 Invalid API key`.

## Установка (fork / локально)

```bash
# клон fork
git clone https://github.com/warelik/perplexity-webui-scraper.git
cd perplexity-webui-scraper
git checkout feat/gateway-session-store

# зависимости (uv)
uv sync --all-extras
# или точечно:
uv sync --extra cli --extra api --extra mcp
```

## Сохранение токена

```bash
# интерактивно (prompt)
uv run perplexity-webui-scraper token set

# аргументом
uv run perplexity-webui-scraper token set 'eyJ...'

# из stdin / paste
pbpaste | uv run perplexity-webui-scraper token set
# или
uv run perplexity-webui-scraper token set < token.txt
```

Полный токен в лог не печатается — только fingerprint.

## Запуск API (proxy + port 7861)

Типичный локальный gateway для CPA:

```bash
# при необходимости HTTP(S)_PROXY / ALL_PROXY уже в окружении
uv run perplexity-webui-scraper api --host 127.0.0.1 --port 7861
```

Опционально переопределить stub-ключи:

```bash
export API_KEYS=123456,other-key
```

## CPA

В конфиге CLI Proxy API укажите:

- base URL → `http://127.0.0.1:7861`
- api-key → `123456` (или значение из `API_KEYS`)

Реальный session token в CPA **не** нужен, если store уже заполнен через `token set`.

## MCP / Devin

MCP читает токен из encrypted store; `PERPLEXITY_SESSION_TOKEN` **не обязателен**.

Порядок:

1. `load_token()` (store)
2. fallback: env `PERPLEXITY_SESSION_TOKEN`

```bash
uv run perplexity-webui-scraper-mcp
# или entrypoint из extras mcp
```

## Совместимость

- `Authorization: Bearer eyJ…` — по-прежнему работает (прямой session JWT).
- Иначе клиент передаёт stub из `API_KEYS` (default `123456`), а сервер подставляет токен из store.

## Ссылки

- Документация upstream: https://henrique-coder.github.io/perplexity-webui-scraper
- Исходный репозиторий: https://github.com/henrique-coder/perplexity-webui-scraper
