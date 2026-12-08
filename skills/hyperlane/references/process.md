# Request processing pipeline

> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.

The current pipeline is `CompiledPipeline::run_request` in `core/src/protocol/inline/impl.rs`.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Listener as "TcpListener"
    participant Server as "Server"
    participant Stream as "Stream"
    participant Context as "Context"
    participant Pipeline as "CompiledPipeline"
    participant ReqMW as "Request middleware"
    participant Route as "Route hook"
    participant RespMW as "Response middleware"

    Client->>Listener: TCP connect
    Listener-->>Server: accepted TcpStream
    Server->>Stream: from_transport / new
    Server->>Context: take_pooled_context
    Server->>Pipeline: from_server

    loop Keep-alive requests
        Server->>Stream: try_fill_http_request(ctx.get_mut_request())
        alt Parse success
            Stream-->>Server: Ok(())
            Server->>Pipeline: run_request(stream, ctx, target)
            Pipeline->>Context: record original HEAD; reset response and attributes
            Pipeline->>Context: clear route params when request middleware exists
            Pipeline->>Context: record original request target
            Pipeline->>Stream: set_closed(false)
            Pipeline->>ReqMW: run request middleware
            ReqMW-->>Pipeline: Status
            alt Request middleware Reject
                Pipeline->>Stream: is_keep_alive(response_allows_keep_alive(...))
            else Continue
                Pipeline->>Pipeline: resolve_route(path)
                alt Route matched
                    Pipeline->>Route: hook.call(stream, ctx)
                    Route-->>Pipeline: Status
                else No route
                    Note over Pipeline: No route hook runs; response middleware still runs
                end
                alt Route Reject
                    Pipeline->>Stream: is_keep_alive(response_allows_keep_alive(...))
                else Continue or no route
                    Pipeline->>RespMW: run response middleware
                    RespMW-->>Pipeline: Status
                    Pipeline->>Stream: is_keep_alive(response_allows_keep_alive(...))
                end
            end
            alt Keep alive
                Note over Server: Parse the next request on the same connection
            else Close
                Server->>Stream: try_flush_write_buffer()
                Note over Server: Return context to pool and finish connection
            end
        else Parse error
            Stream-->>Server: Err(RequestError)
            Server->>Context: reset request-local state
            Server->>Server: reply_to_request_error(...)
            Note over Server: Request-error hooks or default error reply, then flush and finish
        end
    end
```

## Contract details

- `run_request` returns a future and resolves to whether the connection should remain open. The compiled pipeline uses static tables plus segment tries for dynamic/regex routes and a single inline future slot across middleware phases.
- Original HEAD is recorded before request middleware, so method rewrites do not turn a wire HEAD into a body response.
- A missing route is not a parse error and does not invoke request-error hooks. With no writing response middleware, it produces zero bytes; with a sender, the default response may be `200`.
- `Status::Reject` stops later hooks. Connection closure depends on request keep-alive, `stream.closed`, and the response `Connection` policy.
- HTTP/2 and HTTP/3 populate the context first, then call `run_protocol_lifecycle_in_place`, which uses the same `run_request` pipeline.
