# Benchmark inferență (100 segmente, baseline)

| Config | Batch | Beams | Max len | Timp | Segmente/s | BLEU | chrF | TER |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| fast | 32 | 1 | 128 | 4.1 s | 24.2 | 48.30 | 69.75 | 34.97 |
| balanced | 16 | 2 | 128 | 7.9 s | 12.6 | 49.95 | 69.97 | 34.31 |
| quality | 16 | 4 | 128 | 11.3 s | 8.8 | 48.78 | 69.36 | 35.95 |
| quality160 | 16 | 4 | 160 | 11.5 s | 8.7 | 48.78 | 69.36 | 35.95 |
