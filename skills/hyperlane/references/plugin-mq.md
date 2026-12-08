# hyperlane-plugin-mq

> Source baseline: Hyperlane `23.5.0` / `7d8939e4dbab079f97e99c7c1957ccedc1180a12`.

Source: `plugin/mq/src/`.

The plugin provides topic queues, consumer groups, visibility timeouts, acknowledgements, retries, dead-letter queues, and a pluggable `MessageBroker`. It is an explicit helper, not attribute-registered middleware: construct `InMemoryBroker` directly or initialize `MqPlugin` from application code.

## Minimal usable example

```rust
use hyperlane_plugin_mq::{
    DEFAULT_MQ_GROUP, InMemoryBroker, MqConfig, MqError, MqMessage,
};

async fn run() -> Result<(), MqError> {
    let broker: InMemoryBroker = InMemoryBroker::new(
        MqConfig::default()
            .with_max_queue_len(1_000)
            .with_visibility_timeout_ms(30_000)
            .with_default_max_retries(3),
    );

    broker.subscribe_group("orders", "billing").await?;
    let message_id: u64 = broker
        .publish(
            MqMessage::new("orders", b"order-1".to_vec())
                .with_key("customer-7")
                .with_header("trace_id", "abc123")
                .with_ttl_ms(60_000)
                .with_max_retries(3),
        )
        .await?;
    assert!(message_id > 0);

    let delivery: hyperlane_plugin_mq::MqDelivery =
        broker.consume("orders", "billing").await?.expect("queued message");
    assert_eq!(delivery.get_message().get_payload(), b"order-1");
    broker.ack(delivery.get_receipt_id()).await?;

    let stats: hyperlane_plugin_mq::MqStats = broker.stats("orders", "billing").await?;
    assert_eq!(stats.get_acked_total(), 1);
    Ok(())
}
```

If no explicit groups are subscribed, publishing targets `DEFAULT_MQ_GROUP` (`"default"`). Once explicit groups exist, each publish fans out to every registered group. Each group has its own FIFO queue and in-flight leases.

Verification: a scratch consumer probe compiled and ran this broker flow, including the `get_acked_total()` assertion; it did not exercise an external broker backend.

## `InMemoryBroker` API

```text
new(config: MqConfig) -> Self
get_config(&self) -> &MqConfig
subscribe_group(&self, topic: &str, group: &str) -> Result<(), MqError>
publish(&self, message: MqMessage) -> Result<u64, MqError>
consume(&self, topic: &str, group: &str) -> Result<Option<MqDelivery>, MqError>
ack(&self, receipt_id: u64) -> Result<(), MqError>
nack(&self, receipt_id: u64, requeue: bool) -> Result<(), MqError>
stats(&self, topic: &str, group: &str) -> Result<MqStats, MqError>
drain_dlq(&self, topic: &str) -> Vec<MqMessage>
dlq_len(&self, topic: &str) -> usize
dlq_name(&self, topic: &str) -> String
```

All queue operations are `async fn` on the concrete broker. `MqMessage` builders are `new`, `with_key`, `with_header`, `with_ttl_ms`, and `with_max_retries`; generated getters/setters expose id, topic, key, payload, headers, attempts, retry budget, creation time, and expiration time. `MqDelivery` exposes `get_message`, `get_receipt_id`, and `get_group`.

`ack` settles a receipt exactly once. `nack(..., true)` requeues while attempts remain; otherwise it dead-letters. `nack(..., false)` dead-letters immediately. An unacknowledged delivery becomes visible again after `visibility_timeout_ms`; expired message TTLs are dropped. `MqError` variants are `QueueFull`, `UnknownDelivery`, `BrokerClosed`, `MessageExpired`, and `Backend(String)`.

## Plugin singleton and custom brokers

`MqPlugin::init(config)` installs the default in-memory broker once. `MqPlugin::init_with_broker(config, Arc<dyn MessageBroker>)` also creates the built-in broker but records the custom backend; select it explicitly through `get_custom_broker`. `MqPlugin::get`, `get_config`, and `get_broker` return the singleton, active config, and built-in broker respectively.

`MessageBroker` is the external-driver contract:

```text
subscribe_group<'a>(&'a self, topic: &'a str, group: &'a str) -> BrokerFuture<'a, ()>
publish(&self, message: MqMessage) -> BrokerFuture<'_, u64>
consume<'a>(&'a self, topic: &'a str, group: &'a str) -> BrokerFuture<'a, Option<MqDelivery>>
ack(&self, receipt_id: u64) -> BrokerFuture<'_, ()>
nack(&self, receipt_id: u64, requeue: bool) -> BrokerFuture<'_, ()>
stats<'a>(&'a self, topic: &'a str, group: &'a str) -> BrokerFuture<'a, MqStats>
```

`BrokerFuture<'a, T>` is `Pin<Box<dyn Future<Output = Result<T, MqError>> + Send + 'a>>`; trait-object calls therefore await a boxed future, unlike the concrete broker's inherent async methods.
