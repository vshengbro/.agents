# http-compress public API

> Source baseline: Hyperlane `23.9.0` / `6f66ad8dc963383ec3202a94f6ad29fef459d6ba`.

Crate name: `http-compress` (directory `compress/`). The crate root publicly exports only `Compress` and `XxHash3_64`; `brotli`, `gzip`, and `deflate` are private implementation modules.

## `Compress`

```rust
pub enum Compress { Gzip, Deflate, Br, Unknown }
```

Public methods:

```text
pub fn is_unknown(&self) -> bool
pub fn as_str(&self) -> &'static str
pub fn from(header: &HashMap<String, String, BuildHasherDefault<XxHash3_64>>) -> Self
pub fn from_accept_encoding<H>(header: H) -> Option<Self> where H: AsRef<str>
pub fn decode<'a>(&self, data: &'a [u8], buffer_size: usize) -> Cow<'a, [u8]>
pub fn encode<'a>(&self, data: &'a [u8], buffer_size: usize) -> Cow<'a, [u8]>
pub fn encode_into(&self, data: &[u8], out: &mut Vec<u8>) -> bool
```

`encode_into` appends to `out` and avoids a new allocation when capacity suffices. It returns `false` when the selected codec fails; `Unknown` copies the input and returns `true`.

Trait implementations are also public API: `Compress` implements `Default` (`Unknown`), `FromStr<Err = ()>` (unknown tokens become `Unknown`), and `Display` (the coding token, empty for `Unknown`).

```rust
use http_compress::Compress;

let mut wire: Vec<u8> = Vec::new();
let ok: bool = Compress::Gzip.encode_into(b"hello", &mut wire);
assert!(ok);
```

`from_accept_encoding` selects among `gzip`, `deflate`, and `br`; `from` reads a `Content-Encoding` response header map for decoding. They are separate directions. `from_accept_encoding` honors `q=0`, supports `*`, and uses the fixed preference order `br`, `gzip`, `deflate` when qualities tie. `encode` and `decode` return borrowed input for `Unknown`; `encode_into` appends a copy instead.

## `XxHash3_64`

`XxHash3_64` is the crate's `Hasher` implementation. It keeps the hash secret and short-input state in the value, is `Clone`, and implements `Default`.

```rust
use http_compress::XxHash3_64;
use std::hash::Hasher;

let mut hasher: XxHash3_64 = XxHash3_64::default();
hasher.write(b"connection");
let hash: u64 = hasher.finish();
```

## Limits and visibility

- Codec-internal `MAX_DECOMPRESSED_BYTES` is 64 MiB.
- The compression plugin's default decoded-request cap is a separate 16 MiB; see [plugins](plugins.md#compression-and-negotiate-coexist).
- Do not document or call `brotli::encode`, `gzip::*`, or `deflate::*` as consumer API: those modules are private.
