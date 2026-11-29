# Data exchange demo

A Spring Boot service and a Python client exchange orders over HTTP.

The service (`jdogo-examples/src/main/java/com/jdogo/example/DataExchangeServer.java`) is an ordinary `@RestController` that never mentions JDogo. Because `jdogo-spring-boot-starter` is on its classpath, Spring's content negotiation:

- answers `Accept: application/jdogo` with JDogo and anything else with JSON;
- reads request bodies sent as `Content-Type: application/jdogo` into the controller's `List<Order>`.

The client (`client.py`):

1. Fetches `/orders` twice, once as JSON and once as JDogo, and prints both sizes.
2. Checks that both responses decode to the same orders.
3. Posts the orders back as JDogo and checks that the service read all of them.

## Run

```bash
mvn -q install -DskipTests          # once, to build the Java modules
./examples/data-exchange/run.sh
```
