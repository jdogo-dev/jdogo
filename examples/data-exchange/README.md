# JDogo Data Exchange Demo

This demo demonstrates cross-language HTTP content negotiation between a **Java Spring Boot service** (using `jdogo-spring-boot-starter`) and a **Python client**.

## How It Works

1. The Spring Boot backend exposes `/orders` with standard Spring content negotiation.
2. When called with `Accept: application/json`, the service returns standard JSON (2,873 bytes).
3. When called with `Accept: application/jdogo`, the `JDogoHttpMessageConverter` automatically serializes the order list in compact JDogo format (913 bytes, **68.2% payload reduction**).
4. The Python client decodes both payloads and verifies that they are 100% identical.

## Run with One Command

```bash
./run.sh
```
