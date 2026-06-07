# Accounts Service Testing 

## 1. Prepare the environment
```bash
cp env.example .env
```

Make sure `.env` contains the values you want for Postgres, RabbitMQ, JWT, and operator signup secret.

## 2. Start the infrastructure

```bash
docker compose up -d
```

If you changed the image or dependencies, rebuild:

```bash
docker compose up -d --build
```

## 3. Migrations
The Docker Compose service runs `alembic -c alembic.ini upgrade head` before starting the API, so the accounts schema is updated automatically on container startup.

## 4. Open the API docs
After the accounts container is up, open:

- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

## 5. With CLI 
Register a consumer with:

```bash
curl -s -X POST http://localhost:8001/consumers/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@example.com","password":"Passw0rd123","full_name":"Alice Rivera"}'
```

Operator signup requires the `signup_secret` from `ACCOUNTS_OPERATOR_SIGNUP_SECRET`, unless local/dev open signup is explicitly enabled.


## 7. Open RabbitMQ UI
RabbitMQ management is exposed on port 15672 through Docker Compose:

- UI: http://localhost:15672
- Default username/password: from `.env` or `docker-compose.yml`

You can inspect the `platform.events` exchange and verify published messages by binding a temporary queue to the routing key `accounts.user.registered`.

## 8. Inspect database records
Check the `users` table from the Postgres container:

```bash
docker exec -it ev-postgres psql -U ev_user -d accounts -c "SELECT user_id, email, role, created_at FROM users ORDER BY created_at DESC;"
```

## 9. Useful checks
See the accounts container logs:

```bash
docker logs ev-accounts --tail 100
```

Stop the stack:

```bash
docker compose down
```
